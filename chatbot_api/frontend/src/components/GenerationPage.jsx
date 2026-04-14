import React, { useState } from 'react';

function GenerationPage() {
  const [selectedType, setSelectedType] = useState(null);

  return (
    <div className="generation-page">
      <div className="generation-header">
        <div className="generation-header-icon">📈</div>
        <h1 className="generation-header-title">Génération de Documents</h1>
        <p className="generation-header-subtitle">
          Générez automatiquement vos documents de conformité ISO 9001
        </p>
      </div>

      {/* Stats */}
      <div className="stats-banner">
        <div className="stat-item">
          <div className="stat-value"></div>
          <div className="stat-label">Précision</div>
        </div>
        <div className="stat-item">
          <div className="stat-value"></div>
          <div className="stat-label">Documents générés</div>
        </div>
        <div className="stat-item">
          <div className="stat-value"></div>
          <div className="stat-label">Temps moyen</div>
        </div>
      </div>

      {/* Generation Type */}
      <div className="generation-content">
        <h3 className="content-title">Type de génération</h3>
        
        <div className="generation-options">
          <div 
            className={`generation-option ${selectedType === 'report' ? 'selected' : ''}`}
            onClick={() => setSelectedType('report')}
          >
            <span className="option-icon">📋</span>
            <span className="option-label">Rapport</span>
          </div>
          <div 
            className={`generation-option ${selectedType === 'recording' ? 'selected' : ''}`}
            onClick={() => setSelectedType('recording')}
          >
            <span className="option-icon">📝</span>
            <span className="option-label">Enregistrement</span>
          </div>
        </div>

        {selectedType && (
          <>
            <div className="upload-area">
              <div className="upload-icon">👆</div>
              <div className="upload-text">Sélectionner le {selectedType === 'report' ? 'rapport' : 'document'} à générer</div>
              <div className="upload-subtext">Glissez-déposez ou cliquez pour sélectionner</div>
            </div>

            <button className="btn-generate">
              🚀 Lancer la génération
            </button>
          </>
        )}
      </div>
    </div>
  );
}

export default GenerationPage;