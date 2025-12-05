/**
 * Utilitaires de compression et décompression des données
 * Pour optimiser le stockage local
 */

/**
 * Compresse une chaîne JSON (simple, sans bibliothèque externe)
 * Utilise une compression basique en supprimant les espaces
 */
export function compressJSON(data) {
  try {
    const jsonString = JSON.stringify(data);
    // Compression basique : supprime les espaces inutiles
    return jsonString.replace(/\s+/g, ' ').trim();
  } catch (error) {
    console.error('Erreur compression JSON:', error);
    return JSON.stringify(data);
  }
}

/**
 * Décompresse une chaîne JSON
 */
export function decompressJSON(compressedString) {
  try {
    return JSON.parse(compressedString);
  } catch (error) {
    console.error('Erreur décompression JSON:', error);
    return null;
  }
}

/**
 * Compresse les données avant stockage dans localStorage
 * Utilise LZ-string si disponible, sinon compression basique
 */
export async function compressForStorage(data) {
  try {
    // Essayer d'utiliser LZ-string si disponible
    if (typeof window !== 'undefined' && window.LZString) {
      return window.LZString.compress(JSON.stringify(data));
    }
    
    // Sinon, compression basique
    return compressJSON(data);
  } catch (error) {
    console.error('Erreur compression:', error);
    return JSON.stringify(data);
  }
}

/**
 * Décompresse les données depuis localStorage
 */
export async function decompressFromStorage(compressedData) {
  try {
    // Essayer LZ-string si disponible
    if (typeof window !== 'undefined' && window.LZString) {
      const decompressed = window.LZString.decompress(compressedData);
      return decompressed ? JSON.parse(decompressed) : null;
    }
    
    // Sinon, décompression basique
    return decompressJSON(compressedData);
  } catch (error) {
    console.error('Erreur décompression:', error);
    return null;
  }
}

/**
 * Calcule la taille approximative d'un objet en bytes
 */
export function getObjectSize(obj) {
  const jsonString = JSON.stringify(obj);
  return new Blob([jsonString]).size;
}

/**
 * Formate la taille en format lisible
 */
export function formatSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

