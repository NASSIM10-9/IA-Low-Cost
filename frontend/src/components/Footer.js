import React from 'react';
import { useLanguage } from '../context/LanguageContext';
import './Footer.css';

const Footer = () => {
  const { language } = useLanguage();

  return (
    <footer className="App-footer">
      <div className="footer-container">
        <div className="footer-content">
          {/* Section Université */}
          <div className="footer-section">
            <h3 className="footer-title">
              {language === 'fr' ? 'FST-UN' : 'كلية العلوم والتقنيات'}
            </h3>
            <p className="footer-description">
              {language === 'fr'
                ? 'Faculté des Sciences et Techniques de l\'Université de Nouakchott'
                : 'كلية العلوم والتقنيات بجامعة نواكشوط'}
            </p>
            <div className="footer-contact">
              <p>
                <span className="footer-icon">📍</span>
                {language === 'fr'
                  ? 'Nouakchott, Mauritanie'
                  : 'نواكشوط، موريتانيا'}
              </p>
              <p>
                <span className="footer-icon">📧</span>
                contact@fst.univ-nkc.mr
              </p>
              <p>
                <span className="footer-icon">🌐</span>
                www.fst.univ-nkc.mr
              </p>
            </div>
          </div>

          {/* Section Liens Rapides */}
          <div className="footer-section">
            <h4 className="footer-subtitle">
              {language === 'fr' ? 'Liens Rapides' : 'روابط سريعة'}
            </h4>
            <ul className="footer-links">
              <li>
                <a href="#services">
                  {language === 'fr' ? 'Services' : 'الخدمات'}
                </a>
              </li>
              <li>
                <a href="#inscription">
                  {language === 'fr' ? 'Inscription' : 'التسجيل'}
                </a>
              </li>
              <li>
                <a href="#calendrier">
                  {language === 'fr' ? 'Calendrier' : 'التقويم'}
                </a>
              </li>
              <li>
                <a href="#contact">
                  {language === 'fr' ? 'Contact' : 'اتصل بنا'}
                </a>
              </li>
            </ul>
          </div>

          {/* Section À Propos */}
          <div className="footer-section">
            <h4 className="footer-subtitle">
              {language === 'fr' ? 'À Propos' : 'حول'}
            </h4>
            <ul className="footer-links">
              <li>
                <a href="#about">
                  {language === 'fr' ? 'À propos de FST-UN' : 'حول الكلية'}
                </a>
              </li>
              <li>
                <a href="#formations">
                  {language === 'fr' ? 'Formations' : 'التكوينات'}
                </a>
              </li>
              <li>
                <a href="#departements">
                  {language === 'fr' ? 'Départements' : 'الأقسام'}
                </a>
              </li>
              <li>
                <a href="#recherche">
                  {language === 'fr' ? 'Recherche' : 'البحث'}
                </a>
              </li>
            </ul>
          </div>

          {/* Section Projet */}
          <div className="footer-section">
            <h4 className="footer-subtitle">
              {language === 'fr' ? 'Projet' : 'المشروع'}
            </h4>
            <p className="footer-project">
              {language === 'fr'
                ? 'IA Low-Cost pour Services Publics Numériques'
                : 'ذكاء اصطناعي منخفض التكلفة للخدمات العامة الرقمية'}
            </p>
            <p className="footer-challenge">
              {language === 'fr'
                ? 'Défi 514 — La Nuit de l\'Info'
                : 'التحدي 514 — ليلة المعلومات'}
            </p>
            <div className="footer-badges">
              <span className="badge">🌐 Offline</span>
              <span className="badge">🌍 Bilingue</span>
              <span className="badge">⚡ Rapide</span>
            </div>
          </div>
        </div>

        {/* Barre de séparation */}
        <div className="footer-divider"></div>

        {/* Défi Info */}
        <div className="footer-challenge-info">
          <p className="challenge-text">
            {language === 'fr'
              ? 'Défi 514 — La Nuit de l\'Info | Fonctionne en mode offline'
              : 'التحدي 514 — ليلة المعلومات | يعمل في وضع عدم الاتصال'}
          </p>
        </div>

        {/* Copyright */}
        <div className="footer-bottom">
          <p className="footer-copyright">
            © {new Date().getFullYear()} FST-UN —{' '}
            {language === 'fr'
              ? 'Tous droits réservés'
              : 'جميع الحقوق محفوظة'}
          </p>
          <div className="footer-social">
            <a 
              href="https://www.facebook.com" 
              target="_blank" 
              rel="noopener noreferrer"
              className="social-link" 
              aria-label="Facebook"
            >
              📘
            </a>
            <a 
              href="https://www.twitter.com" 
              target="_blank" 
              rel="noopener noreferrer"
              className="social-link" 
              aria-label="Twitter"
            >
              🐦
            </a>
            <a 
              href="https://www.linkedin.com" 
              target="_blank" 
              rel="noopener noreferrer"
              className="social-link" 
              aria-label="LinkedIn"
            >
              💼
            </a>
            <a 
              href="mailto:contact@fst.univ-nkc.mr" 
              className="social-link" 
              aria-label="Email"
            >
              📧
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
