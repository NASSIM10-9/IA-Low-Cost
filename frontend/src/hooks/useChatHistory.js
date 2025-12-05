/**
 * Hook personnalisé pour gérer l'historique du chat
 */
import { useState, useEffect, useCallback } from 'react';

const CHAT_HISTORY_KEY = 'chat_history';
const MAX_HISTORY_ITEMS = 50;

export function useChatHistory() {
  const [history, setHistory] = useState([]);

  const loadHistory = useCallback(() => {
    try {
      const stored = localStorage.getItem(CHAT_HISTORY_KEY);
      if (stored) {
        const parsed = JSON.parse(stored);
        setHistory(Array.isArray(parsed) ? parsed : []);
      }
    } catch (error) {
      console.error('Erreur chargement historique:', error);
      setHistory([]);
    }
  }, []);

  // Charger l'historique au démarrage
  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const saveHistory = useCallback((newHistory) => {
    try {
      // Limiter à MAX_HISTORY_ITEMS
      const limited = newHistory.slice(-MAX_HISTORY_ITEMS);
      localStorage.setItem(CHAT_HISTORY_KEY, JSON.stringify(limited));
      setHistory(limited);
    } catch (error) {
      console.error('Erreur sauvegarde historique:', error);
    }
  }, []);

  const addToHistory = useCallback((message) => {
    setHistory(prev => {
      const newHistory = [...prev, {
        ...message,
        timestamp: Date.now()
      }];
      saveHistory(newHistory);
      return newHistory;
    });
  }, [saveHistory]);

  const clearHistory = useCallback(() => {
    localStorage.removeItem(CHAT_HISTORY_KEY);
    setHistory([]);
  }, []);

  const exportHistory = useCallback(() => {
    try {
      const dataStr = JSON.stringify(history, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(dataBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `chat-history-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Erreur export historique:', error);
    }
  }, [history]);

  return {
    history,
    addToHistory,
    clearHistory,
    exportHistory,
    loadHistory
  };
}

