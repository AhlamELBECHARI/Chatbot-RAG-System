// src/api/ApiClient.js
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const ApiClient = {
  // ✅ Chat simple (NON-STREAMING)
  async chat(question, k = 3) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, k })
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return await response.json();
    } catch (error) {
      console.error('Chat error:', error);
      throw error;
    }
  },

  // ✅ Chat avec STREAMING
  async chatStream(question, k = 3, onChunk) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, k })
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
            onChunk(line.slice(6));
          }
        }
      }
    } catch (error) {
      console.error('Chat stream error:', error);
      throw error;
    }
  },

  // ✅ Analyse de conformité
  async analyzeCompliance(file) {
    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        body: formData
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return await response.json();
    } catch (error) {
      console.error('Compliance analysis error:', error);
      throw error;
    }
  },

  // ✅ Récupérer les modèles
  async getModels() {
    try {
      const response = await fetch(`${API_BASE_URL}/models`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return await response.json();
    } catch (error) {
      console.error('Get models error:', error);
      return { 
        models: ['llama-3.3-70b-versatile'],
        current: 'llama-3.3-70b-versatile'
      };
    }
  },

  // ✅ Health check
  async healthCheck() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return await response.json();
    } catch (error) {
      console.error('Health check error:', error);
      return { status: 'error', rag_ready: false, models_available: [] };
    }
  }
};

export default ApiClient;
