// src/hooks/useChat.js - Hook CORRIGÉ qui filtre les balises <think>
import { useState, useCallback } from 'react';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Fonction pour nettoyer la réponse (supprimer <think>...</think>)
const cleanResponse = (text) => {
  if (!text) return '';
  
  // Supprimer les balises <think>...</think> et leur contenu
  let cleaned = text.replace(/<think>[\s\S]*?<\/think>/gi, '');
  
  // Supprimer aussi si la balise n'est pas fermée (streaming en cours)
  cleaned = cleaned.replace(/<think>[\s\S]*/gi, '');
  
  // Nettoyer les espaces multiples
  cleaned = cleaned.replace(/\n{3,}/g, '\n\n');
  
  // Supprimer les espaces au début
  cleaned = cleaned.trim();
  
  return cleaned;
};

export const useChat = () => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedModel, setSelectedModel] = useState('llama-3.3-70b-versatile');

  // Envoyer un message avec streaming
  const sendMessageStream = useCallback(async (question) => {
    setIsLoading(true);
    setError(null);

    try {
      // Ajouter le message utilisateur
      const userMessage = {
        id: Date.now(),
        text: question,
        role: 'user',
        sources: []
      };
      setMessages(prev => [...prev, userMessage]);

      // Créer un message assistant
      const assistantId = Date.now() + 1;
      let rawText = '';

      setMessages(prev => [...prev, {
        id: assistantId,
        text: '',
        role: 'assistant',
        sources: []
      }]);

      // Appeler l'endpoint /chat/stream du backend
      try {
        const response = await fetch(`${API_BASE_URL}/chat/stream`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question, k: 3, model: selectedModel, stream: true })
        });

        if (!response.ok) throw new Error(`HTTP ${response.status}`);

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          
          const chunk = decoder.decode(value);
          const lines = chunk.split('\n');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              rawText += line.slice(6);
              
              // ✅ NETTOYER LE TEXTE (supprimer <think>)
              const cleanedText = cleanResponse(rawText);
              
              setMessages(prev => prev.map(msg => 
                msg.id === assistantId 
                  ? { ...msg, text: cleanedText }
                  : msg
              ));
            }
          }
        }

        // Nettoyage final après streaming
        const finalCleanedText = cleanResponse(rawText);
        setMessages(prev => prev.map(msg => 
          msg.id === assistantId 
            ? { ...msg, text: finalCleanedText }
            : msg
        ));

      } catch (streamError) {
        console.warn('Stream error, trying simple chat:', streamError);
        
        // Fallback: utiliser l'endpoint /chat simple
        const response = await fetch(`${API_BASE_URL}/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question, k: 3, model: selectedModel })
        });

        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const fullResponse = await response.json();
        
        // ✅ NETTOYER LA RÉPONSE
        const cleanedResponse = cleanResponse(fullResponse.response || '');
        
        setMessages(prev => prev.map(msg => 
          msg.id === assistantId 
            ? { 
                ...msg, 
                text: cleanedResponse || 'Pas de réponse',
                sources: fullResponse.sources || []
              }
            : msg
        ));
      }

    } catch (err) {
      setError(err.message || 'Erreur');
      console.error('Chat error:', err);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, [selectedModel]);

  const getModels = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/models`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data.models || ['llama-3.3-70b-versatile'];
    } catch (err) {
      console.error('Get models error:', err);
      return ['llama-3.3-70b-versatile'];
    }
  }, []);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  return {
    messages,
    isLoading,
    error,
    selectedModel,
    setSelectedModel,
    sendMessageStream,
    getModels,
    clearMessages
  };
};

export default useChat;