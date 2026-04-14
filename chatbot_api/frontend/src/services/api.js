import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const chatWithISO = async (question, k = 3) => {
  try {
    const response = await api.post('/chat', {
      question,
      k,
      stream: false
    });
    return response.data;
  } catch (error) {
    console.error('Erreur API chat:', error);
    throw error;
  }
};

export const chatStream = async (question, onChunk, onComplete) => {
  try {
    const response = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        question,
        stream: true
      }),
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let fullResponse = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n\n');
      
      lines.forEach(line => {
        if (line.startsWith('data: ')) {
          const content = line.replace('data: ', '');
          if (content && content !== '[DONE]') {
            fullResponse += content;
            if (onChunk) onChunk(content);
          }
        }
      });
    }

    if (onComplete) onComplete(fullResponse);
    return fullResponse;
  } catch (error) {
    console.error('Erreur streaming:', error);
    throw error;
  }
};

export const analyzeCompliance = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const response = await axios.post(`${API_BASE_URL}/analyze`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Erreur analyse:', error);
    throw error;
  }
};

export const getModels = async () => {
  try {
    const response = await api.get('/models');
    return response.data.models;
  } catch (error) {
    console.error('Erreur modèles:', error);
    return ['llama-3.3-70b-versatile'];
  }
};

export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('Erreur health check:', error);
    return { status: 'error' };
  }
};

export default api;