import React, { useState } from 'react';
import Navbar from './components/Navbar';
import HomePage from './components/HomePage';
import ChatBox from './components/ChatBox';
import AnalysisPage from './components/AnalysisPage';
import GenerationPage from './components/GenerationPage';
import LoginModal from './components/LoginModal';
import SignupModal from './components/SignupModal';
import './styles/global.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState('');
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showSignupModal, setShowSignupModal] = useState(false);

  const handleChatClick = () => {
    if (!isLoggedIn) {
      setShowLoginModal(true);
    } else {
      setCurrentPage('chat');
    }
  };

  const handleLogin = (email) => {
    setIsLoggedIn(true);
    setUserName(email.split('@')[0]);
    setShowLoginModal(false);
    setCurrentPage('chat');
  };

  const handleSignup = (name) => {
    setIsLoggedIn(true);
    setUserName(name);
    setShowSignupModal(false);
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
        onChatClick={handleChatClick}
        onLoginClick={() => setShowLoginModal(true)}
        onSignupClick={() => setShowSignupModal(true)}
      />

      {currentPage === 'home' && <HomePage onChatClick={handleChatClick} />}
      {currentPage === 'chat' && <ChatBox userName={userName} />}
      {currentPage === 'analyse' && <AnalysisPage />}
      {currentPage === 'generation' && <GenerationPage />}
      {currentPage === 'verification' && (
        <div style={{ minHeight: 'calc(100vh - 60px)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '60px', marginBottom: '20px' }}>✅</div>
            <h2 style={{ fontSize: '28px', marginBottom: '10px', color: 'var(--color-text)' }}>Vérification</h2>
            <p style={{ color: 'var(--color-text-secondary)' }}>Fonctionnalité en développement</p>
          </div>
        </div>
      )}
      {currentPage === 'dashboard' && (
        <div style={{ minHeight: 'calc(100vh - 60px)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '60px', marginBottom: '20px' }}>📈</div>
            <h2 style={{ fontSize: '28px', marginBottom: '10px', color: 'var(--color-text)' }}>Dashboard</h2>
            <p style={{ color: 'var(--color-text-secondary)' }}>Fonctionnalité en développement</p>
          </div>
        </div>
      )}

      {showLoginModal && (
        <LoginModal 
          onClose={() => setShowLoginModal(false)}
          onLogin={handleLogin}
          onSwitchToSignup={() => {
            setShowLoginModal(false);
            setShowSignupModal(true);
          }}
        />
      )}

      {showSignupModal && (
        <SignupModal 
          onClose={() => setShowSignupModal(false)}
          onSignup={handleSignup}
          onSwitchToLogin={() => {
            setShowSignupModal(false);
            setShowLoginModal(true);
          }}
        />
      )}
    </div>
  );
}

export default App;