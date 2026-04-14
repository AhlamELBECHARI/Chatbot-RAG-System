import React, { useRef, useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import useChat from '../hooks/useChat.js';

function ChatBox({ userName }) {
  const { messages, isLoading, sendMessageStream, selectedModel, setSelectedModel, clearMessages } = useChat();
  const [inputValue, setInputValue] = useState('');
  const [models, setModels] = useState(['llama-3.3-70b-versatile']);
  const chatMessagesRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    const loadModels = async () => {
      try {
        const response = await fetch('http://localhost:8000/models');
        const data = await response.json();
        if (data.models) setModels(data.models);
      } catch (err) {
        console.error('Erreur chargement modèles:', err);
      }
    };
    loadModels();
  }, []);

  const handleInputChange = (e) => {
    setInputValue(e.target.value);
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 100) + 'px';
    }
  };

  const sendMessage = async () => {
    if (inputValue.trim() === '' || isLoading) return;
    const questionToSend = inputValue;
    setInputValue('');
    if (textareaRef.current) textareaRef.current.style.height = 'auto';
    try {
      await sendMessageStream(questionToSend);
    } catch (err) {
      console.error('Erreur envoi message:', err);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  useEffect(() => {
    if (chatMessagesRef.current) {
      chatMessagesRef.current.scrollTop = chatMessagesRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  // ✅ Composants personnalisés pour react-markdown
  const markdownComponents = {
    h1: ({ children }) => <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginTop: '1rem', marginBottom: '0.75rem', color: 'var(--primary-color, #0891b2)' }}>{children}</h1>,
    h2: ({ children }) => <h2 style={{ fontSize: '1.25rem', fontWeight: 700, marginTop: '0.875rem', marginBottom: '0.625rem', color: 'var(--primary-color, #0891b2)' }}>{children}</h2>,
    h3: ({ children }) => <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: '0.75rem', marginBottom: '0.5rem', color: 'var(--primary-color, #0891b2)' }}>{children}</h3>,
    h4: ({ children }) => <h4 style={{ fontSize: '1rem', fontWeight: 700, marginTop: '0.625rem', marginBottom: '0.375rem' }}>{children}</h4>,
    
    p: ({ children }) => <p style={{ margin: '0.75rem 0', lineHeight: '1.6', wordWrap: 'break-word' }}>{children}</p>,
    
    strong: ({ children }) => <strong style={{ fontWeight: 700, color: 'var(--text-primary, #1f2937)' }}>{children}</strong>,
    
    em: ({ children }) => <em style={{ fontStyle: 'italic', color: 'var(--text-primary, #1f2937)' }}>{children}</em>,
    
    ul: ({ children }) => <ul style={{ margin: '0.5rem 0', paddingLeft: '1.75rem', lineHeight: '1.7' }}>{children}</ul>,
    ol: ({ children }) => <ol style={{ margin: '0.5rem 0', paddingLeft: '1.75rem', lineHeight: '1.7' }}>{children}</ol>,
    
    li: ({ children }) => <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>{children}</li>,
    
    code: ({ children }) => <code style={{ backgroundColor: 'rgba(0,0,0,0.05)', padding: '0.2rem 0.4rem', borderRadius: '0.25rem', fontFamily: 'monospace', fontSize: '0.9rem' }}>{children}</code>,
    
    blockquote: ({ children }) => <blockquote style={{ borderLeft: '4px solid var(--primary-color, #0891b2)', paddingLeft: '1rem', marginLeft: 0, marginRight: 0, color: 'var(--text-secondary, #6b7280)', fontStyle: 'italic' }}>{children}</blockquote>,
    
    a: ({ children, href }) => <a href={href} style={{ color: 'var(--primary-color, #0891b2)', textDecoration: 'underline', cursor: 'pointer' }}>{children}</a>,
  };

  return (
    <div className="chat-page">
      {/* Model Selector */}
      <div style={{ 
        padding: '1rem 2rem', 
        background: 'var(--bg-card)', 
        borderBottom: '1px solid var(--border-color)',
        display: 'flex',
        gap: '1rem',
        alignItems: 'center'
      }}>
        <label style={{ fontWeight: 600, fontSize: '0.875rem' }}>Modèle:</label>
        <select 
          value={selectedModel}
          onChange={(e) => setSelectedModel(e.target.value)}
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            border: '1px solid var(--border-color)',
            background: 'var(--bg-secondary)',
            color: 'var(--text-primary)',
            cursor: 'pointer',
            fontSize: '0.875rem'
          }}
        >
          {models.map(model => (
            <option key={model} value={model}>{model}</option>
          ))}
        </select>
        <button 
          onClick={clearMessages} 
          style={{ 
            marginLeft: 'auto', 
            padding: '0.5rem 1rem', 
            borderRadius: '0.5rem', 
            border: '1px solid var(--border-color)', 
            background: 'var(--bg-secondary)', 
            cursor: 'pointer',
            fontSize: '0.875rem',
            fontWeight: 500
          }}
        >
          🗑️ Effacer
        </button>
      </div>

      <div className="chat-messages" ref={chatMessagesRef}>
        {messages.length === 0 ? (
          <div className="welcome-chat">
            <div className="welcome-chat-icon">💬</div>
            <h2 className="welcome-chat-title">Chat ISO 9001</h2>
            <p className="welcome-chat-subtitle">Posez vos questions sur les normes ISO 9001. Connecté au backend Groq RAG</p>
          </div>
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className={`message ${msg.role}`}>
              <div className="message-avatar" data-role={msg.role}>
                {msg.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content markdown-content">
                {/* ✅ RENDU MARKDOWN AVEC COMPOSANTS PERSONNALISÉS */}
                <ReactMarkdown components={markdownComponents}>
                  {msg.text}
                </ReactMarkdown>
                {msg.sources && msg.sources.length > 0 && (
                  <div className="message-sources" style={{ marginTop: '1rem', paddingTop: '0.75rem', borderTop: '1px solid rgba(0,0,0,0.1)' }}>
                    <strong>📚 Sources:</strong>
                    <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
                      {msg.sources.map((source, i) => (
                        <li key={i} style={{ fontSize: '0.875rem', marginBottom: '0.25rem' }}>
                          {source}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="message assistant">
            <div className="message-avatar" data-role="assistant">🤖</div>
            <div className="message-content" style={{ display: 'flex', gap: '4px', padding: '12px 16px' }}>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
            </div>
          </div>
        )}
      </div>

      <div className="chat-input-area">
        <div className="input-wrapper">
          <textarea
            ref={textareaRef}
            className="chat-input"
            placeholder="Posez votre question..."
            value={inputValue}
            onChange={handleInputChange}
            onKeyDown={handleKeyDown}
            rows="1"
            disabled={isLoading}
          />
        </div>
        <button 
          className="send-btn" 
          onClick={sendMessage} 
          disabled={!inputValue.trim() || isLoading}
        >
          📤
        </button>
      </div>
    </div>
  );
}

export default ChatBox;