/**
 * Barre de recherche avancée pour services et FAQ
 */
import React, { useState, useCallback, useMemo } from 'react';
import { useLanguage } from '../context/LanguageContext';
import { apiService } from '../services/apiService';
import './SearchBar.css';

const SearchBar = ({ onResultSelect, services = [] }) => {
  const { language } = useLanguage();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [showResults, setShowResults] = useState(false);

  // Recherche dans les services locaux
  const searchLocal = useCallback((searchQuery) => {
    if (!searchQuery.trim()) {
      return [];
    }

    const queryLower = searchQuery.toLowerCase();
    const searchTerms = queryLower.split(/\s+/);

    return services.filter(service => {
      const title = (service.title || '').toLowerCase();
      const description = (service.description || '').toLowerCase();
      const category = (service.category || '').toLowerCase();

      return searchTerms.some(term => 
        title.includes(term) || 
        description.includes(term) || 
        category.includes(term)
      );
    }).slice(0, 10); // Limiter à 10 résultats
  }, [services]);

  // Recherche avec debounce
  const handleSearch = useCallback(async (searchQuery) => {
    setQuery(searchQuery);
    
    if (!searchQuery.trim()) {
      setResults([]);
      setShowResults(false);
      return;
    }

    setIsSearching(true);
    setShowResults(true);

    try {
      // Recherche locale immédiate
      const localResults = searchLocal(searchQuery);
      
      // Recherche FAQ en ligne si disponible
      let faqResults = [];
      if (navigator.onLine) {
        try {
          faqResults = await apiService.searchFAQ(searchQuery, language, 5);
        } catch (e) {
          // Ignorer les erreurs de recherche FAQ
        }
      }

      // Combiner les résultats
      const combined = [
        ...localResults.map(r => ({ type: 'service', ...r })),
        ...faqResults.map(r => ({ type: 'faq', ...r }))
      ];

      setResults(combined);
    } catch (error) {
      console.error('Erreur recherche:', error);
      setResults([]);
    } finally {
      setIsSearching(false);
    }
  }, [searchLocal, language]);

  // Debounce pour éviter trop de requêtes
  const debouncedSearch = useMemo(
    () => {
      let timeout;
      return (value) => {
        clearTimeout(timeout);
        timeout = setTimeout(() => handleSearch(value), 300);
      };
    },
    [handleSearch]
  );

  const handleInputChange = (e) => {
    const value = e.target.value;
    setQuery(value);
    debouncedSearch(value);
  };

  const handleResultClick = (result) => {
    if (onResultSelect) {
      onResultSelect(result);
    }
    setShowResults(false);
    setQuery('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Escape') {
      setShowResults(false);
    }
  };

  return (
    <div className="search-bar-container">
      <div className="search-input-wrapper">
        <span className="search-icon">🔍</span>
        <input
          type="text"
          value={query}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onFocus={() => query && setShowResults(true)}
          placeholder={
            language === 'fr'
              ? 'Rechercher un service ou une question...'
              : 'ابحث عن خدمة أو سؤال...'
          }
          className="search-input"
          aria-label={language === 'fr' ? 'Barre de recherche' : 'شريط البحث'}
        />
        {isSearching && (
          <span className="search-loading" aria-label={language === 'fr' ? 'Recherche en cours' : 'جاري البحث'}>
            <span className="spinner"></span>
          </span>
        )}
        {query && !isSearching && (
          <button
            onClick={() => {
              setQuery('');
              setResults([]);
              setShowResults(false);
            }}
            className="search-clear"
            aria-label={language === 'fr' ? 'Effacer' : 'مسح'}
          >
            ✕
          </button>
        )}
      </div>

      {showResults && results.length > 0 && (
        <div className="search-results">
          {results.map((result, idx) => (
            <div
              key={idx}
              className="search-result-item"
              onClick={() => handleResultClick(result)}
              role="button"
              tabIndex={0}
              onKeyPress={(e) => e.key === 'Enter' && handleResultClick(result)}
            >
              <div className="result-icon">
                {result.type === 'service' ? '📋' : '❓'}
              </div>
              <div className="result-content">
                <div className="result-title">
                  {result.type === 'service' ? result.title : result.question}
                </div>
                <div className="result-description">
                  {result.type === 'service' 
                    ? result.description 
                    : result.answer?.substring(0, 100) + '...'}
                </div>
                {result.category && (
                  <div className="result-category">{result.category}</div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {showResults && query && !isSearching && results.length === 0 && (
        <div className="search-no-results">
          {language === 'fr'
            ? 'Aucun résultat trouvé'
            : 'لم يتم العثور على نتائج'}
        </div>
      )}
    </div>
  );
};

export default React.memo(SearchBar);

