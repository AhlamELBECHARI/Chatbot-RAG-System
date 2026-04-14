import { useState, useEffect, useRef } from 'react';
import { chatWithRAG } from '../services/api';

export default function ChatBox({ userName }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const data = await chatWithRAG(input);
      const botMessage = {
        role: 'assistant',
        content: data.response,
        sources: data.sources
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: `❌ Erreur: ${error.message}`
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-page">
      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="welcome-chat">
            <div className="welcome-chat-icon">💬</div>
            <h2 className="welcome-chat-title">Chat ISO 9001</h2>
            <p className="welcome-chat-subtitle">Posez vos questions sur les normes ISO 9001</p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              <div className={`message-avatar ${msg.role}`}>
                {msg.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content">
                <p>{msg.content}</p>
                {msg.sources && msg.sources.length > 0 && (
                  <div className="message-sources">
                    📚 Sources: {msg.sources.join(', ')}
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="message assistant">
            <div className="message-avatar assistant">🤖</div>
            <div className="message-content">
              <div className="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <form onSubmit={handleSendMessage} className="input-wrapper">
          <textarea 
            className="chat-input" 
            placeholder="Posez votre question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            rows="1"
            disabled={loading}
          />
          <button className="send-btn" type="submit" disabled={loading}>
            📤
          </button>
        </form>
      </div>
    </div>
  );
}
