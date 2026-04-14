export default function HomePage({ onStartChat, setCurrentPage }) {
  return (
    <div className="home-page">
      <div className="home-container">
        <div className="home-icon">🛡️</div>
        <h1 className="home-title">Assistant ISO 9001</h1>
        <p className="home-subtitle">
          Transformez votre approche de la conformité ISO 9001 avec une intelligence artificielle de pointe.
        </p>

        <div className="home-features">
          <div className="feature-card">
            <div className="feature-card-icon">🎯</div>
            <div className="feature-card-title">IA Spécialisée</div>
            <div className="feature-card-text">Réponses précises basées sur les normes ISO 9001</div>
          </div>
          <div className="feature-card">
            <div className="feature-card-icon">⏰</div>
            <div className="feature-card-title">Disponible 24/7</div>
            <div className="feature-card-text">Assistance continue pour vos questions</div>
          </div>
          <div className="feature-card">
            <div className="feature-card-icon">✔️</div>
            <div className="feature-card-title">Conforme</div>
            <div className="feature-card-text">Garantie de réponses conformes aux exigences ISO</div>
          </div>
        </div>

        <div className="home-cta">
          <button className="btn-primary" onClick={onStartChat}>
            Démarrer le Chat
          </button>
        </div>
      </div>
    </div>
  );
}
