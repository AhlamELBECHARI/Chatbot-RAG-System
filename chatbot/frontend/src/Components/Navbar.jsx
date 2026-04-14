export default function Navbar({ 
  currentPage, 
  setCurrentPage, 
  isLoggedIn, 
  userName, 
  onLogout, 
  onChatClick 
}) {
  return (
    <div className="navbar">
      <div className="navbar-logo">
        <span className="navbar-logo-icon">🛡️</span>
        <span>Assistant ISO</span>
      </div>

      <ul className="navbar-nav">
        <li>
          <a
            className={currentPage === 'home' ? 'nav-link active' : 'nav-link'}
            onClick={() => setCurrentPage('home')}
          >
            Accueil
          </a>
        </li>

        <li>
          <a
            className={currentPage === 'chat' ? 'nav-link active' : 'nav-link'}
            onClick={onChatClick}
          >
            Chat ISO
          </a>
        </li>

        <li>
          <a
            className={currentPage === 'analyze' ? 'nav-link active' : 'nav-link'}
            onClick={() => setCurrentPage('analyze')}
          >
            Analyse
          </a>
        </li>
      </ul>

      <div className="navbar-auth">
        {!isLoggedIn ? (
          <>
            <button className="btn-login" onClick={() => setCurrentPage('login')}>
              Se connecter
            </button>
          </>
        ) : (
          <div className="user-profile">
            <div className="user-avatar">
              {userName.charAt(0).toUpperCase()}
            </div>
            <div className="user-name">{userName}</div>
            <button className="btn-logout" onClick={onLogout}>
              Déconnexion
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
