import React from 'react';

function Navbar({ currentPage, setCurrentPage, isLoggedIn, userName, onLogout, onChatClick, onLoginClick, onSignupClick }) {
  const navItems = [
    { id: 'home', label: 'Accueil' },
    { id: 'chat', label: 'Chat ISO' },
    { id: 'analyse', label: 'Analyse' },
    { id: 'generation', label: 'Génération' },
    { id: 'verification', label: 'Vérification' },
    { id: 'dashboard', label: 'dashboard' },
  ];

  return (
    <nav className="navbar">
      <div className="navbar-logo">
        <span className="navbar-logo-icon">🛡️</span>
        <span>ISO Assistant</span>
      </div>

      <ul className="navbar-nav">
        {navItems.map(item => (
          <li key={item.id}>
            <a 
              onClick={() => item.id === 'chat' ? onChatClick() : setCurrentPage(item.id)}
              className={`nav-link ${currentPage === item.id ? 'active' : ''}`}
            >
              {item.label}
            </a>
          </li>
        ))}
      </ul>

      <div className="navbar-auth" style={{ display: isLoggedIn ? 'none' : 'flex' }}>
        <button className="btn-login" onClick={onLoginClick}>Se connecter</button>
        <button className="btn-signup" onClick={onSignupClick}>S'inscrire</button>
      </div>

      <div className="user-profile" style={{ display: isLoggedIn ? 'flex' : 'none' }}>
        <div className="user-avatar">{userName.charAt(0).toUpperCase()}</div>
        <div className="user-name">{userName}</div>
        <button className="btn-logout" onClick={onLogout}>Déconnexion</button>
      </div>
    </nav>
  );
}

export default Navbar;