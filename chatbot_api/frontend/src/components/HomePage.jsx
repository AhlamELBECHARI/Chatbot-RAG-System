import React from 'react';

function HomePage({ onChatClick }) {
  return (
    <div className="home-page">
      <div className="home-container">
        <div className="home-icon">🛡️</div>
        <h1 className="home-title">Assistant ISO 9001</h1>
        <p className="home-subtitle">
          Transformez votre approche de la conformité ISO 9001 avec une intelligence artificielle de pointe et une interface pensée pour l'excellence opérationnelle.
        </p>

        {/* Stats Section */}
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value"></div>
            <div className="stat-label">Précision</div>
            <div className="stat-icon">🎯</div>
          </div>
          <div className="stat-card">
            <div className="stat-value"></div>
            <div className="stat-label">Documents analysés</div>
            <div className="stat-icon">📋</div>
          </div>
          <div className="stat-card">
            <div className="stat-value"></div>
            <div className="stat-label">Temps moyen</div>
            <div className="stat-icon">⏱️</div>
          </div>
        </div>

        {/* Features */}
        <div className="features-section">
          <h2 className="features-title">Fonctionnalités Principales</h2>
          <div className="home-features">
            <div className="feature-card">
              <div className="feature-card-icon">🎯</div>
              <div className="feature-card-title">IA Spécialisée</div>
              <div className="feature-card-text">Réponses précises basées sur les normes ISO 9001 actualisées</div>
            </div>
            <div className="feature-card">
              <div className="feature-card-icon">⏰</div>
              <div className="feature-card-title">Disponible 24/7</div>
              <div className="feature-card-text">Assistance continue pour vos questions de conformité</div>
            </div>
            <div className="feature-card">
              <div className="feature-card-icon">✔️</div>
              <div className="feature-card-title">Conforme aux standards</div>
              <div className="feature-card-text">Garantie de réponses conformes aux exigences ISO</div>
            </div>
          </div>
        </div>

        <div className="home-cta">
          <button className="btn-primary" onClick={onChatClick}>Démarrer le Chat</button>
        </div>
      </div>
    </div>
  );
}

export default HomePage;