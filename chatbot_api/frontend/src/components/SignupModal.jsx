import React, { useState } from 'react';

function SignupModal({ onClose, onSignup, onSwitchToLogin }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (name && email && password) {
      onSignup(name);
      setName('');
      setEmail('');
      setPassword('');
    } else {
      alert('Veuillez remplir tous les champs');
    }
  };

  return (
    <div className="modal active">
      <div className="modal-content">
        <span className="close-modal" onClick={onClose}>&times;</span>
        <h2 className="modal-title">S'inscrire</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Nom complet</label>
            <input 
              type="text" 
              className="form-input" 
              placeholder="Jean Dupont"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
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
          <button type="submit" className="btn-form">S'inscrire</button>
        </form>
        <div className="modal-footer">
          Déjà inscrit? <a onClick={onSwitchToLogin}>Se connecter</a>
        </div>
      </div>
    </div>
  );
}

export default SignupModal;