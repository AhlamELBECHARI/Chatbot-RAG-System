import { useState } from "react";


function AnalyzePage() {
  const [file, setFile] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");


  const handleFileChange = (e) => {
    setFile(e.target.files[0] || null);
    setResults([]);
    setError("");
  };


  const handleAnalyze = async () => {
    if (!file) {
      setError("Choisissez un fichier à analyser.");
      return;
    }
    setLoading(true);
    setError("");


    try {
      const formData = new FormData();
      formData.append("file", file);


      const resp = await fetch("http://127.0.0.1:8000/analyze", {
        method: "POST",
        body: formData,
      });


      if (!resp.ok) {
        throw new Error(`Erreur serveur ${resp.status}`);
      }


      const data = await resp.json();
      setResults(data);
    } catch (e) {
      setError(e.message || "Erreur lors de l'analyse.");
    } finally {
      setLoading(false);
    }
  };


  return (
    <div className="home-page">
    <div className="home-container">
    <div className="analyze-header">
    <h1 className="home-title">Analyse de conformité</h1>
    <p className="analyze-subtitle">
    Importez une procédure ou une fiche de non-conformité pour vérifier sa conformité avec ISO 9001.
    </p>
    </div>
        <div className="analyze-actions">
      <input type="file" onChange={handleFileChange} />
      <button
        className="btn-primary"
        onClick={handleAnalyze}
        disabled={loading}
      >
        {loading ? "Analyse en cours..." : "Analyser"}
      </button>
    </div>


    {error && (
      <p style={{ color: "red", marginBottom: 16 }}>{error}</p>
    )}


    {results.length > 0 && (
      <div className="analyze-card">
        <div className="analyze-table-wrapper">
          <table className="analyze-table">
            <thead>
              <tr>
                <th>Exigence ISO</th>
                <th>Résumé de l'exigence</th>
                <th>Conformité</th>
                <th>Justification</th>
                <th>Actions correctives recommandées</th>
              </tr>
            </thead>
            <tbody>
              {results.map((r, idx) => (
                <tr key={idx}>
                  <td>{r.exigence_iso}</td>
                  <td>{r.resume_exigence}</td>
                  <td>
                    <span
                      className={
                        r.conformite === "Oui"
                          ? "badge-oui"
                          : r.conformite === "Non"
                          ? "badge-non"
                          : "badge-partiel"
                      }
                    >
                      {r.conformite}
                    </span>
                  </td>
                  <td>{r.justification}</td>
                  <td>{r.actions_correctives}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    )}


    {results.length === 0 && !loading && !error && (
      <p style={{ color: "#64748b", marginTop: 20 }}>
        Aucune analyse pour le moment. Importez un fichier puis cliquez sur "Analyser".
      </p>
    )}
  </div>
</div>
);


}
export default AnalyzePage;