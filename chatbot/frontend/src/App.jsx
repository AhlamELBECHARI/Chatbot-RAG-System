import AnalyzePage from './Components/AnalyzePage';


import { useState } from 'react';
import './index.css';
import Navbar from './Components/Navbar';
import HomePage from './Components/HomePage';
import ChatBox from './Components/ChatBox';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState('');

  const handleLogin = (name) => {
    setUserName(name);
    setIsLoggedIn(true);
    setCurrentPage('chat');
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setUserName('');
    setCurrentPage('home');
  };

  return (
    <div className="app">
      <Navbar 
        currentPage={currentPage}
        setCurrentPage={setCurrentPage}
        isLoggedIn={isLoggedIn}
        userName={userName}
        onLogout={handleLogout}
        onChatClick={() => {
          if (!isLoggedIn) {
            setCurrentPage('login');
          } else {
            setCurrentPage('chat');
          }
        }}
      />

      {currentPage === 'home' && (
        <HomePage 
          onStartChat={() => {
            if (!isLoggedIn) {
              setCurrentPage('login');
            } else {
              setCurrentPage('chat');
            }
          }}
          setCurrentPage={setCurrentPage}
        />
      )}

      {currentPage === 'chat' && isLoggedIn && (
        <ChatBox userName={userName} />
      )}
      

      {currentPage === 'analyze' && isLoggedIn && (
        <AnalyzePage />
      )}



      {currentPage === 'login' && (
        <LoginModal onLogin={handleLogin} onClose={() => setCurrentPage('home')} />
      )}
    </div>
  );
}

function LoginModal({ onLogin, onClose }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (email && password) {
      onLogin(email.split('@')[0]);
    }
  };

  return (
    <div className="modal active">
      <div className="modal-content">
        <span className="close-modal" onClick={onClose}>&times;</span>
        <h2 className="modal-title">Se connecter</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Email</label>
            <input 
              type="email" 
              className="form-input" 
              placeholder="votre@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label className="form-label">Mot de passe</label>
            <input 
              type="password" 
              className="form-input" 
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button className="btn-form">Se connecter</button>
        </form>
      </div>
    </div>
  );
}

export default App;
