/**
 * Utilitaires de validation et sanitization des données
 */

/**
 * Sanitize une chaîne de caractères (protection XSS basique)
 */
export function sanitizeString(str) {
  if (typeof str !== 'string') return '';
  
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

/**
 * Valide un email
 */
export function isValidEmail(email) {
  if (!email || typeof email !== 'string') return false;
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email.trim());
}

/**
 * Valide un numéro de téléphone (format flexible)
 */
export function isValidPhone(phone) {
  if (!phone || typeof phone !== 'string') return false;
  // Accepte les formats internationaux et locaux
  const phoneRegex = /^[\d\s\+\-\(\)]{8,20}$/;
  return phoneRegex.test(phone.trim());
}

/**
 * Valide les données d'un formulaire
 */
export function validateForm(formData, schema) {
  const errors = {};
  
  for (const [field, rules] of Object.entries(schema)) {
    const value = formData[field];
    
    if (rules.required && (!value || value.trim() === '')) {
      errors[field] = rules.requiredMessage || `${field} est requis`;
      continue;
    }
    
    if (value && rules.type === 'email' && !isValidEmail(value)) {
      errors[field] = rules.emailMessage || 'Email invalide';
      continue;
    }
    
    if (value && rules.type === 'phone' && !isValidPhone(value)) {
      errors[field] = rules.phoneMessage || 'Numéro de téléphone invalide';
      continue;
    }
    
    if (value && rules.minLength && value.length < rules.minLength) {
      errors[field] = rules.minLengthMessage || `Minimum ${rules.minLength} caractères`;
      continue;
    }
    
    if (value && rules.maxLength && value.length > rules.maxLength) {
      errors[field] = rules.maxLengthMessage || `Maximum ${rules.maxLength} caractères`;
      continue;
    }
  }
  
  return {
    isValid: Object.keys(errors).length === 0,
    errors
  };
}

/**
 * Échappe les caractères HTML pour prévenir XSS
 */
export function escapeHtml(text) {
  if (typeof text !== 'string') return '';
  
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;'
  };
  
  return text.replace(/[&<>"']/g, m => map[m]);
}

/**
 * Valide une URL
 */
export function isValidUrl(url) {
  if (!url || typeof url !== 'string') return false;
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
}

/**
 * Nettoie un objet en supprimant les propriétés vides/null/undefined
 */
export function cleanObject(obj) {
  const cleaned = {};
  for (const [key, value] of Object.entries(obj)) {
    if (value !== null && value !== undefined && value !== '') {
      cleaned[key] = value;
    }
  }
  return cleaned;
}

