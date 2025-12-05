/**
 * Utilitaire de recherche fuzzy avec Fuse.js
 * Recherche côté client pour mode offline
 */
import Fuse from 'fuse.js';

/**
 * Crée un moteur de recherche pour la FAQ
 * @param {Array} faqList - Liste des FAQ
 * @returns {Function} Fonction de recherche
 */
export function createSearch(faqList) {
  const options = {
    keys: [
      { name: 'question_fr', weight: 0.4 },
      { name: 'question_ar', weight: 0.4 },
      { name: 'answer_fr', weight: 0.15 },
      { name: 'answer_ar', weight: 0.15 },
      { name: 'tags', weight: 0.1 }
    ],
    threshold: 0.3, // Seuil de similarité (0 = exact, 1 = tout)
    includeScore: true,
    minMatchCharLength: 2,
    ignoreLocation: true,
    findAllMatches: true
  };

  const fuse = new Fuse(faqList, options);

  return (query, lang = 'fr') => {
    if (!query || query.trim() === '') {
      // Retourner les 5 premières FAQ les plus fréquentes
      return faqList
        .sort((a, b) => (b.frequency || 0) - (a.frequency || 0))
        .slice(0, 5)
        .map(item => ({ item, score: 0 }));
    }

    const results = fuse.search(query);
    
    // Filtrer et trier par score
    return results
      .filter(result => result.score < 0.5) // Seuil de pertinence
      .slice(0, 10); // Top 10 résultats
  };
}

/**
 * Recherche par tags
 */
export function searchByTags(faqList, tags, lang = 'fr') {
  return faqList.filter(faq => {
    if (!faq.tags || !Array.isArray(faq.tags)) return false;
    return tags.some(tag => 
      faq.tags.some(faqTag => 
        faqTag.toLowerCase().includes(tag.toLowerCase())
      )
    );
  });
}

/**
 * Recherche par catégorie
 */
export function searchByCategory(faqList, category, lang = 'fr') {
  return faqList.filter(faq => {
    if (faq.category === category) return true;
    if (faq.tags && faq.tags.includes(category)) return true;
    return false;
  });
}


