import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useLanguage } from '../context/LanguageContext';
import { apiService } from '../services/apiService';
import { useChatHistory } from '../hooks/useChatHistory';
import './ChatInterface.css';

const ChatInterface = React.memo(({ isOnline, connectionQuality }) => {
  const { language } = useLanguage();
  const { history, addToHistory, clearHistory, exportHistory } = useChatHistory();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(true);
  const [showHistoryMenu, setShowHistoryMenu] = useState(false);
  const messagesEndRef = useRef(null);

  // Charger l'historique au démarrage
  useEffect(() => {
    if (history.length > 0 && messages.length === 0) {
      // Optionnel : charger les derniers messages de l'historique
      // setMessages(history.slice(-10));
    }
  }, [history, messages.length]);

  const loadSuggestions = useCallback(async () => {
    try {
      const suggs = await apiService.getSuggestions(language, 5);
      setSuggestions(suggs);
    } catch (error) {
      console.error('Erreur chargement suggestions:', error);
    }
  }, [language]);

  useEffect(() => {
    // Réinitialiser les messages lors du changement de langue
    setMessages([]);
    // Charger les suggestions (mini-modèle local)
    loadSuggestions();
  }, [language, loadSuggestions]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      type: 'user',
      content: input
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await apiService.query(input, language, isOnline);
      
      // Vérifier si c'est depuis le cache
      const queryKey = `query_${input}_${language}`;
      const isCached = apiService.queryCache && apiService.queryCache.has(queryKey);
      
      const botMessage = {
        type: 'bot',
        content: formatResponse(response, language),
        fromCache: isCached
      };

      setMessages(prev => {
        const newMessages = [...prev, botMessage];
        // Sauvegarder dans l'historique
        addToHistory(userMessage);
        addToHistory(botMessage);
        return newMessages;
      });
      setShowSuggestions(false); // Masquer les suggestions après envoi
    } catch (error) {
      console.error('Erreur:', error);
      const errorMessage = {
        type: 'bot',
        content: language === 'fr'
          ? 'Désolé, une erreur est survenue. Veuillez réessayer.'
          : 'عذراً، حدث خطأ. يرجى المحاولة مرة أخرى.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const formatResponse = useCallback((response, lang) => {
    if (response.type === 'service') {
      let text = `${response.title}\n\n${response.description}\n\n`;
      
      if (response.focus === 'steps' || !response.focus) {
        text += lang === 'fr' ? 'Étapes :\n' : 'الخطوات:\n';
        response.steps.forEach((step, i) => {
          text += `${i + 1}. ${step}\n`;
        });
      }
      
      if (response.focus === 'documents' || !response.focus) {
        text += `\n${lang === 'fr' ? 'Documents nécessaires :\n' : 'الوثائق المطلوبة:\n'}`;
        response.documents.forEach((doc, i) => {
          text += `• ${doc}\n`;
        });
      }
      
      if (response.info) {
        text += `\n${response.info}`;
      }
      
      return text;
    } else if (response.type === 'faq') {
      return `${response.question}\n\n${response.answer}`;
    } else {
      return response.answer || response.content || '';
    }
  }, []);

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>
          {language === 'fr' ? 'Posez votre question' : 'اطرح سؤالك'}
        </h2>
        <div className="chat-actions">
          <button
            className="history-button"
            onClick={() => setShowHistoryMenu(!showHistoryMenu)}
            title={language === 'fr' ? 'Historique' : 'السجل'}
            aria-label={language === 'fr' ? 'Historique' : 'السجل'}
          >
            📜
          </button>
          {showHistoryMenu && (
            <div className="history-menu">
              <button onClick={exportHistory}>
                {language === 'fr' ? '📥 Exporter' : '📥 تصدير'}
              </button>
              <button onClick={clearHistory}>
                {language === 'fr' ? '🗑️ Effacer' : '🗑️ مسح'}
              </button>
            </div>
          )}
        </div>
      </div>
      
      <div className="messages-container">
        {messages.length === 0 && (
          <div className="welcome-message">
            <div className="welcome-icon">👋</div>
            <p>{language === 'fr' 
              ? 'Bonjour ! Comment puis-je vous aider ?' 
              : 'مرحبا! كيف يمكنني مساعدتك؟'}</p>
            
            {/* Suggestions basées sur le mini-modèle local */}
            {showSuggestions && suggestions.length > 0 && (
              <div className="suggestions-container">
                <p className="suggestions-title">
                  {language === 'fr' ? 'Questions fréquentes :' : 'الأسئلة المتكررة:'}
                </p>
                <div className="suggestions-list">
                  {suggestions.map((sugg, idx) => (
                    <button
                      key={idx}
                      className="suggestion-button"
                      onClick={() => {
                        setInput(sugg.question);
                        setShowSuggestions(false);
                      }}
                    >
                      {sugg.question}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
        {messages.map((msg, idx) => (
          <div 
            key={idx} 
            className={`message ${msg.type}`}
            style={{ animationDelay: `${idx * 0.1}s` }}
          >
            <div className="message-content">
              {msg.content.split('\n').map((line, i) => (
                <React.Fragment key={i}>
                  {line}
                  {i < msg.content.split('\n').length - 1 && <br />}
                </React.Fragment>
              ))}
              {msg.fromCache && (
                <div className="cache-indicator" title={language === 'fr' ? 'Réponse depuis le cache' : 'إجابة من الذاكرة المؤقتة'}>
                  💾 {language === 'fr' ? 'Cache' : 'مخزن مؤقت'}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message bot">
            <div className="message-content loading">
              <span className="typing-dots">
                <span>.</span><span>.</span><span>.</span>
              </span>
              {language === 'fr' ? 'Réflexion' : 'جاري التفكير'}
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder={
            language === 'fr'
              ? 'Tapez votre question...'
              : 'اكتب سؤالك...'
          }
          className="chat-input"
          disabled={loading}
        />
        <button
          onClick={handleSend}
          disabled={loading || !input.trim()}
          className="send-button"
        >
          {language === 'fr' ? 'Envoyer' : 'إرسال'}
        </button>
      </div>
    </div>
  );
});

ChatInterface.displayName = 'ChatInterface';

export default ChatInterface;

