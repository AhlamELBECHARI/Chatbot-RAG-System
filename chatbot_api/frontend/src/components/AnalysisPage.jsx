import React, { useState, useEffect } from 'react';
import useCompliance from '../hooks/useCompliance';

function AnalysisPage() {
  const { analysisResult, isAnalyzing, error, analyzeDocument, clearAnalysis } = useCompliance();
  const [selectedFile, setSelectedFile] = useState(null);
  const [analysisType, setAnalysisType] = useState('rapport'); // 'rapport' ou 'enregistrement'

  useEffect(() => {
    console.log('📊 analysisResult:', analysisResult);
    console.log('⏳ isAnalyzing:', isAnalyzing);
    console.log('❌ error:', error);
  }, [analysisResult, isAnalyzing, error]);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      console.log('✅ Fichier sélectionné:', file.name);
      setSelectedFile(file);
      clearAnalysis();
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      console.warn('⚠️ Aucun fichier sélectionné');
      return;
    }

    console.log('🚀 Lancement de l\'analyse...');
    try {
      const result = await analyzeDocument(selectedFile);
      console.log('✅ Résultat reçu:', result);
    } catch (err) {
      console.error('❌ Erreur analyse:', err);
    }
  };

  return (
    <div className="analysis-page">
      {/* ✅ SECTION 1: TYPE D'ANALYSE (si pas de résultat) */}
      {!analysisResult ? (
        <>
          <div className="analysis-header">
            <h1 className="analysis-header-title">Analyse ISO 9001</h1>
            <p className="analysis-header-subtitle">
              Sélectionnez le type d'analyse à effectuer
            </p>
          </div>

          {/* Type d'analyse selector */}
          <div className="analysis-type-section" style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: '2rem',
            marginBottom: '2rem',
            padding: '2rem',
            background: 'var(--bg-secondary)',
            borderRadius: '1rem'
          }}>
            <button
              onClick={() => setAnalysisType('rapport')}
              style={{
                padding: '2rem',
                borderRadius: '0.75rem',
                border: `3px solid ${analysisType === 'rapport' ? 'var(--color-primary)' : 'var(--border-color)'}`,
                background: analysisType === 'rapport' ? 'rgba(33, 128, 141, 0.1)' : 'transparent',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '0.75rem',
                fontSize: '1.1rem',
                fontWeight: 600,
                color: 'var(--text-primary)'
              }}
            >
              <span style={{ fontSize: '2rem' }}>📋</span>
              Rapport
            </button>

            <button
              onClick={() => setAnalysisType('enregistrement')}
              style={{
                padding: '2rem',
                borderRadius: '0.75rem',
                border: `3px solid ${analysisType === 'enregistrement' ? 'var(--color-primary)' : 'var(--border-color)'}`,
                background: analysisType === 'enregistrement' ? 'rgba(33, 128, 141, 0.1)' : 'transparent',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '0.75rem',
                fontSize: '1.1rem',
                fontWeight: 600,
                color: 'var(--text-primary)'
              }}
            >
              <span style={{ fontSize: '2rem' }}>📊</span>
              Enregistrement
            </button>
          </div>

          {/* Stats Banner */}
          <div className="stats-banner" style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(3, 1fr)',
            gap: '2rem',
            marginBottom: '2rem',
            padding: '2rem',
            background: 'var(--bg-secondary)',
            borderRadius: '1rem'
          }}>
            <div className="stat-item" style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-primary)' }}>
                98.5%
              </div>
              <div className="stat-label" style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
                Précision
              </div>
            </div>
            <div className="stat-item" style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-primary)' }}>
                1,247
              </div>
              <div className="stat-label" style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
                Documents analysés
              </div>
            </div>
            <div className="stat-item" style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-primary)' }}>
                2.3s
              </div>
              <div className="stat-label" style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
                Temps moyen
              </div>
            </div>
          </div>

          {/* Upload Area */}
          <label className="upload-area" style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '1rem',
            padding: '3rem',
            border: '2px dashed var(--border-color)',
            borderRadius: '1rem',
            cursor: 'pointer',
            transition: 'all 0.3s ease',
            background: 'var(--bg-secondary)',
            marginBottom: '2rem',
            minHeight: '250px'
          }}
          onDragOver={(e) => {
            e.preventDefault();
            e.currentTarget.style.borderColor = 'var(--color-primary)';
            e.currentTarget.style.background = 'rgba(33, 128, 141, 0.05)';
          }}
          onDragLeave={(e) => {
            e.currentTarget.style.borderColor = 'var(--border-color)';
            e.currentTarget.style.background = 'var(--bg-secondary)';
          }}
          >
            <div className="upload-icon" style={{ fontSize: '3rem' }}>📁</div>
            <div className="upload-text" style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              Sélectionner le {analysisType === 'rapport' ? 'rapport' : 'document'} à analyser
            </div>
            <div className="upload-subtext" style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
              Glissez-déposez ou cliquez pour sélectionner
            </div>
            {selectedFile && (
              <div style={{ 
                marginTop: '1rem', 
                fontSize: '0.95rem', 
                color: 'var(--color-primary)',
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}>
                ✓ {selectedFile.name}
              </div>
            )}
            <input 
              type="file" 
              onChange={handleFileChange}
              accept=".pdf,.docx,.doc,.txt,.md,.xlsx,.xlsm"
              style={{ display: 'none' }}
            />
          </label>

          {error && (
            <div style={{
              padding: '1rem',
              background: 'rgba(239, 68, 68, 0.1)',
              border: '1px solid #ef4444',
              borderRadius: '0.5rem',
              color: '#ef4444',
              marginBottom: '1rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem'
            }}>
              ❌ {error}
            </div>
          )}

          {/* Analyse Button */}
          <button 
            className="btn-analyze" 
            onClick={handleAnalyze}
            disabled={!selectedFile || isAnalyzing}
            style={{ 
              width: '100%',
              padding: '1rem',
              borderRadius: '0.75rem',
              fontSize: '1.1rem',
              fontWeight: 600,
              background: 'var(--color-primary)',
              color: 'white',
              border: 'none',
              cursor: !selectedFile || isAnalyzing ? 'not-allowed' : 'pointer',
              opacity: !selectedFile || isAnalyzing ? 0.5 : 1,
              transition: 'all 0.3s ease',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.5rem'
            }}
          >
            {isAnalyzing ? (
              <>
                <span style={{ animation: 'spin 1s linear infinite' }}>⏳</span>
                Analyse en cours...
              </>
            ) : selectedFile ? (
              <>
                🔍 Lancer l'analyse
              </>
            ) : (
              <>
                📁 Sélectionnez un fichier d'abord
              </>
            )}
          </button>
        </>
      ) : (
        /* ✅ SECTION 2: RÉSULTATS */
        <>
          <div className="analysis-header">
            <h1 className="analysis-header-title">Résultats d'Analyse</h1>
            <p className="analysis-header-subtitle">
              Type: <strong>{analysisType === 'rapport' ? 'Rapport' : 'Enregistrement'}</strong> • 
              Document: <strong>{selectedFile?.name}</strong>
            </p>
          </div>

          {/* Score Circle */}
          <div className="results-header" style={{
            display: 'flex',
            alignItems: 'center',
            gap: '3rem',
            padding: '2rem',
            background: 'var(--bg-secondary)',
            borderRadius: '1rem',
            marginBottom: '2rem'
          }}>
            <div className="score-circle" style={{
              width: '150px',
              height: '150px',
              borderRadius: '50%',
              background: `conic-gradient(var(--color-primary) 0deg ${(analysisResult?.taux_conformite || 0) * 3.6}deg, var(--bg-card) 0deg)`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: 'var(--shadow-lg)',
              flexShrink: 0
            }}>
              <div style={{
                width: '130px',
                height: '130px',
                borderRadius: '50%',
                background: 'var(--bg-secondary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <div className="score-value" style={{
                  fontSize: '3rem',
                  fontWeight: 700,
                  color: 'var(--color-primary)'
                }}>
                  {analysisResult?.taux_conformite || 0}%
                </div>
              </div>
            </div>

            <div style={{ flex: 1 }}>
              <h2 style={{ 
                marginBottom: '1rem', 
                color: 'var(--text-primary)',
                fontSize: '1.5rem',
                fontWeight: 700
              }}>
                Score de Conformité ISO 9001
              </h2>
              <p style={{ 
                color: 'var(--text-secondary)', 
                marginBottom: '1.5rem',
                lineHeight: 1.6
              }}>
                {analysisResult?.taux_conformite >= 80 
                  ? '✅ Excellent niveau de conformité' 
                  : analysisResult?.taux_conformite >= 60 
                  ? '⚠️ Niveau acceptable avec améliorations nécessaires' 
                  : '❌ Actions correctives urgentes recommandées'}
              </p>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <button 
                  className="btn-action" 
                  onClick={() => {
                    clearAnalysis();
                    setSelectedFile(null);
                  }}
                  style={{
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.5rem',
                    border: '1px solid var(--border-color)',
                    background: 'transparent',
                    color: 'var(--text-primary)',
                    cursor: 'pointer',
                    fontWeight: 600,
                    transition: 'all 0.3s ease'
                  }}
                >
                  ↩️ Retour
                </button>
                <button 
                  className="btn-action primary"
                  style={{
                    padding: '0.75rem 1.5rem',
                    borderRadius: '0.5rem',
                    background: 'var(--color-primary)',
                    color: 'white',
                    border: 'none',
                    cursor: 'pointer',
                    fontWeight: 600,
                    transition: 'all 0.3s ease'
                  }}
                >
                  ⬇️ Télécharger
                </button>
              </div>
            </div>
          </div>

          {/* Requirements Table */}
          <div className="requirements-section" style={{
            background: 'var(--bg-secondary)',
            borderRadius: '1rem',
            padding: '2rem',
            marginBottom: '2rem'
          }}>
            <h3 style={{ 
              marginBottom: '1.5rem', 
              color: 'var(--text-primary)',
              fontSize: '1.3rem',
              fontWeight: 700
            }}>
              📋 Exigences ISO Analysées ({analysisResult?.exigences_analysees || 0})
            </h3>
            
            {analysisResult?.resultats && analysisResult.resultats.length > 0 ? (
              <div style={{
                overflowX: 'auto',
                borderRadius: '0.5rem',
                border: '1px solid var(--border-color)'
              }}>
                <table style={{
                  width: '100%',
                  borderCollapse: 'collapse',
                  background: 'var(--bg-card)'
                }}>
                  <thead>
                    <tr style={{
                      background: 'var(--bg-secondary)',
                      borderBottom: '2px solid var(--border-color)'
                    }}>
                      <th style={{ 
                        padding: '1rem', 
                        textAlign: 'left', 
                        fontWeight: 700,
                        color: 'var(--text-primary)',
                        borderRight: '1px solid var(--border-color)'
                      }}>Exigence ISO</th>
                      <th style={{ 
                        padding: '1rem', 
                        textAlign: 'left', 
                        fontWeight: 700,
                        color: 'var(--text-primary)',
                        borderRight: '1px solid var(--border-color)'
                      }}>Résumé</th>
                      <th style={{ 
                        padding: '1rem', 
                        textAlign: 'center', 
                        fontWeight: 700,
                        color: 'var(--text-primary)',
                        borderRight: '1px solid var(--border-color)',
                        width: '120px'
                      }}>Conformité</th>
                      <th style={{ 
                        padding: '1rem', 
                        textAlign: 'left', 
                        fontWeight: 700,
                        color: 'var(--text-primary)',
                        borderRight: '1px solid var(--border-color)'
                      }}>Justification</th>
                      <th style={{ 
                        padding: '1rem', 
                        textAlign: 'left', 
                        fontWeight: 700,
                        color: 'var(--text-primary)'
                      }}>Actions correctives</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analysisResult.resultats.map((req, idx) => (
                      <tr 
                        key={idx}
                        style={{
                          borderBottom: '1px solid var(--border-color)',
                          transition: 'background 0.3s ease'
                        }}
                        onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(33, 128, 141, 0.05)'}
                        onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
                      >
                        <td style={{ 
                          padding: '1rem', 
                          color: 'var(--text-primary)',
                          fontWeight: 500,
                          borderRight: '1px solid var(--border-color)',
                          fontSize: '0.9rem'
                        }}>
                          {req.exigence || '-'}
                        </td>
                        <td style={{ 
                          padding: '1rem', 
                          color: 'var(--text-secondary)',
                          borderRight: '1px solid var(--border-color)',
                          fontSize: '0.9rem',
                          maxWidth: '200px',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis'
                        }}>
                          {req.resume || '-'}
                        </td>
                        <td style={{ 
                          padding: '1rem', 
                          textAlign: 'center',
                          borderRight: '1px solid var(--border-color)'
                        }}>
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '0.5rem',
                            padding: '0.5rem 0.75rem',
                            borderRadius: '0.35rem',
                            fontSize: '0.85rem',
                            fontWeight: 600,
                            background: req.conformite === 'Oui' 
                              ? 'rgba(34, 197, 94, 0.15)' 
                              : req.conformite === 'Partiel' 
                              ? 'rgba(245, 158, 11, 0.15)' 
                              : 'rgba(239, 68, 68, 0.15)',
                            color: req.conformite === 'Oui' 
                              ? '#22c55e' 
                              : req.conformite === 'Partiel' 
                              ? '#f59e0b' 
                              : '#ef4444'
                          }}>
                            {req.conformite === 'Oui' && '✓'}
                            {req.conformite === 'Partiel' && '⚠'}
                            {req.conformite === 'Non' && '✗'}
                            {' '}{req.conformite}
                          </span>
                        </td>
                        <td style={{ 
                          padding: '1rem', 
                          color: 'var(--text-secondary)',
                          borderRight: '1px solid var(--border-color)',
                          fontSize: '0.9rem',
                          maxWidth: '250px',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis'
                        }}>
                          {req.justification || '-'}
                        </td>
                        <td style={{ 
                          padding: '1rem', 
                          color: 'var(--text-secondary)',
                          fontSize: '0.9rem',
                          maxWidth: '250px',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis'
                        }}>
                          {req.actions_correctives || '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div style={{
                padding: '3rem',
                textAlign: 'center',
                background: 'var(--bg-card)',
                borderRadius: '0.5rem',
                color: 'var(--text-secondary)'
              }}>
                ⚠️ Aucun résultat d'analyse disponible
              </div>
            )}
          </div>
        </>
      )}

      {/* Spin animation for loading */}
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}

export default AnalysisPage;
