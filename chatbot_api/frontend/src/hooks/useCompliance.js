// src/hooks/useCompliance.js
import { useState, useCallback } from 'react';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const useCompliance = () => {
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState(null);

  /**
   * Analyser un document - Appelle l'endpoint POST /analyze du backend
   */
  const analyzeDocument = useCallback(async (file) => {
    setIsAnalyzing(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      // ✅ Appel à /analyze
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      // ✅ Parser la réponse
      const result = await response.json();

      // ✅ Vérifier si la réponse est un tableau (ancien format)
      let processedResult;
      if (Array.isArray(result)) {
        // Ancien format : juste un tableau
        processedResult = {
          success: true,
          filename: file.name,
          sections_analyzed: result.length,
          taux_conformite: Math.round((result.filter(r => r.conformite === 'Oui').length / result.length) * 100),
          exigences_analysees: result.length,
          resultats: result.map(r => ({
            exigence: r.exigence_iso,
            resume: r.resume_exigence,
            conformite: r.conformite,
            justification: r.justification,
            actions_correctives: r.actions_correctives,
          }))
        };
      } else {
        // Nouveau format : objet structuré
        processedResult = result;
      }

      // ✅ Vérifier le succès
      if (!processedResult.success) {
        throw new Error(processedResult.message || 'Erreur lors de l\'analyse');
      }

      console.log('✅ Résultat analysé:', processedResult);
      setAnalysisResult(processedResult);
      return processedResult;

    } catch (err) {
      const errorMsg = err.message || 'Erreur lors de l\'analyse';
      setError(errorMsg);
      console.error('❌ Compliance analysis error:', err);
      throw err;
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const clearAnalysis = useCallback(() => {
    setAnalysisResult(null);
    setError(null);
  }, []);

  return {
    analysisResult,
    isAnalyzing,
    error,
    analyzeDocument,
    clearAnalysis
  };
};

export default useCompliance;
