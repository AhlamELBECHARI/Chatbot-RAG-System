import React, { useState } from 'react';

function LoginModal({ onClose, onLogin, onSwitchToSignup }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (email && password) {
      onLogin(email);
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
          <button type="submit" className="btn-form">Se connecter</button>
        </form>
        <div className="modal-footer">
          Pas encore de compte? <a onClick={onSwitchToSignup}>S'inscrire</a>
        </div>
      </div>
    </div>
  );
}

export default LoginModal;