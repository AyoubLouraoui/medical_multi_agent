import React, { useState, useEffect, useRef } from 'react';

const API_BASE = 'http://localhost:8000';

const PRESETS = [
  {
    id: 'respiratory',
    name: 'Syndrome Respiratoire Simple',
    description: 'Toux sèche, nez qui coule et léger mal de gorge.',
    icon: '🫁',
    symptoms: "Bonjour, j'ai une toux sèche depuis deux jours, le nez qui coule et un léger mal de gorge."
  },
  {
    id: 'red_flags',
    name: 'Cas d\'Alerte (Red Flags)',
    description: 'Douleur thoracique forte, essoufflement et fatigue.',
    icon: '🚨',
    symptoms: "Bonjour, j'ai une douleur très forte à la poitrine depuis ce matin. J'ai aussi du mal à respirer et je me sens très fatigué."
  },
  {
    id: 'benign',
    name: 'Cas Bénin / Léger',
    description: 'Petite égratignure et piqûre de moustique légère.',
    icon: '🦟',
    symptoms: "Bonjour, j'ai une petite égratignure sur le bras et une piqûre de moustique qui me gratte légèrement."
  }
];

export default function App() {
  const [threadId, setThreadId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [status, setStatus] = useState(null); // API response object
  const [inputText, setInputText] = useState('');
  const [physicianComment, setPhysicianComment] = useState('');
  const chatEndRef = useRef(null);

  // Scroll to bottom of chat when messages change
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [status?.messages, loading]);

  // Start a new session
  const initializeSession = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/sessions/start`, { method: 'POST' });
      if (!res.ok) throw new Error("Impossible de démarrer une session.");
      const data = await res.json();
      setThreadId(data.thread_id);
      setStatus(null);
      setSymptoms('');
      setInputText('');
      setPhysicianComment('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // On mount, initialize session
  useEffect(() => {
    initializeSession();
  }, []);

  // Submit initial case
  const handleStartConsultation = async (symptomsText) => {
    const textToSubmit = symptomsText || symptoms;
    if (!textToSubmit.trim()) {
      setError('Veuillez saisir ou sélectionner des symptômes.');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/consultation/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ thread_id: threadId, symptoms: textToSubmit })
      });
      if (!res.ok) throw new Error("Échec du démarrage de la consultation.");
      const data = await res.json();
      setStatus(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Submit patient answer
  const handleSubmitAnswer = async (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    setLoading(true);
    setError('');
    const answer = inputText;
    setInputText('');
    try {
      const res = await fetch(`${API_BASE}/consultation/resume`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ thread_id: threadId, patient_answer: answer })
      });
      if (!res.ok) throw new Error("Échec de l'envoi de la réponse.");
      const data = await res.json();
      setStatus(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Submit physician review
  const handleSubmitPhysicianReview = async (e) => {
    e.preventDefault();
    if (!physicianComment.trim()) {
      setError("Veuillez saisir les directives ou prescriptions médicales.");
      return;
    }
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/consultation/resume`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ thread_id: threadId, physician_treatment: physicianComment })
      });
      if (!res.ok) throw new Error("Échec de la validation par le médecin.");
      const data = await res.json();
      setStatus(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Premium Header */}
      <header className="header-glass">
        <div className="header-content">
          <div className="logo-section">
            <span className="logo-icon">🩺</span>
            <h1>Diagnostic Médical Multi-Agents</h1>
          </div>
          <div className="session-badge">
            Session ID: <span className="session-id">{threadId || 'Non initialisé'}</span>
            <button className="reset-btn" onClick={initializeSession} title="Nouvelle Consultation">🔄</button>
          </div>
        </div>
      </header>

      {/* Main content container */}
      <main className="main-content">
        {error && <div className="error-toast">⚠️ {error}</div>}

        {/* SCREEN 1: Setup / Intake */}
        {!status && (
          <div className="screen-card onboarding-screen">
            <h2>Orientation Clinique Préliminaire</h2>
            <p className="subtitle">Choisissez un cas préconfiguré ou saisissez vos propres symptômes pour lancer la simulation.</p>
            
            <div className="preset-grid">
              {PRESETS.map((preset) => (
                <button 
                  key={preset.id} 
                  className={`preset-card ${preset.id === 'red_flags' ? 'red-card' : ''}`}
                  onClick={() => handleStartConsultation(preset.symptoms)}
                >
                  <span className="preset-icon">{preset.icon}</span>
                  <h3>{preset.name}</h3>
                  <p>{preset.description}</p>
                </button>
              ))}
            </div>

            <div className="divider"><span>OU</span></div>

            <div className="custom-input-box">
              <h3>Saisir un cas personnalisé</h3>
              <textarea
                placeholder="Décrivez vos symptômes en détails (ex: J'ai mal à la tête et de la fièvre depuis hier...)"
                value={symptoms}
                onChange={(e) => setSymptoms(e.target.value)}
                rows={4}
              />
              <button 
                className="action-btn primary-btn" 
                onClick={() => handleStartConsultation()}
                disabled={loading}
              >
                {loading ? 'Démarrage...' : 'Commencer la Consultation'}
              </button>
            </div>
            
            <div className="legal-disclaimer">
              <span className="disclaimer-icon">⚖️</span>
              <p>Ce système est un outil pédagogique de simulation d'orientation clinique préliminaire. Il ne s'agit pas d'un dispositif médical et il ne fournit pas de diagnostic définitif. Ce système ne remplace pas une consultation médicale.</p>
            </div>
          </div>
        )}

        {/* SCREEN 2 & 3 & 4: Consultation in progress */}
        {status && (
          <div className="consultation-layout">
            {/* Sidebar info */}
            <aside className="sidebar-glass">
              <h3>Détails du Cas</h3>
              <div className="info-item">
                <span className="info-label">Statut :</span>
                <span className={`status-badge status-${status.status}`}>
                  {status.status === 'questioning' ? 'Interrogation Patient' : 
                   status.status === 'waiting_physician' ? 'Attente Médecin' : 'Rapport Émis'}
                </span>
              </div>
              <div className="info-item">
                <span className="info-label">Questions posées :</span>
                <span className="info-value">{status.question_count} / 5</span>
              </div>

              {/* Progress bar */}
              <div className="progress-bar-container">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${(status.question_count / 5) * 100}%` }}
                />
              </div>

              {status.diagnostic_summary && (
                <div className="sidebar-section">
                  <h4>Orientation Préliminaire</h4>
                  <p className="summary-preview">{status.diagnostic_summary.substring(0, 120)}...</p>
                </div>
              )}
            </aside>

            {/* Main Interactive Screen Area */}
            <div className="interactive-area">
              
              {/* SCREEN 2: Questioning Patient */}
              {status.status === 'questioning' && (
                <div className="screen-card chat-card">
                  <div className="chat-messages">
                    {status.messages.map((msg, idx) => (
                      <div key={idx} className={`chat-bubble-wrapper ${msg.role === 'patient' ? 'user-wrapper' : 'agent-wrapper'}`}>
                        <div className={`chat-bubble ${msg.role === 'patient' ? 'patient-bubble' : 'agent-bubble'}`}>
                          <p>{msg.content}</p>
                        </div>
                      </div>
                    ))}
                    {loading && (
                      <div className="chat-bubble-wrapper agent-wrapper">
                        <div className="chat-bubble agent-bubble loading-bubble">
                          <span className="dot"></span>
                          <span className="dot"></span>
                          <span className="dot"></span>
                        </div>
                      </div>
                    )}
                    <div ref={chatEndRef} />
                  </div>

                  <form onSubmit={handleSubmitAnswer} className="chat-input-area">
                    <input
                      type="text"
                      placeholder="Saisissez votre réponse ici..."
                      value={inputText}
                      onChange={(e) => setInputText(e.target.value)}
                      disabled={loading}
                    />
                    <button type="submit" className="send-btn" disabled={loading || !inputText.trim()}>
                      Envoyer ➔
                    </button>
                  </form>
                </div>
              )}

              {/* SCREEN 3: Physician Review Portal */}
              {status.status === 'waiting_physician' && (
                <div className="screen-card physician-card">
                  <div className="physician-header">
                    <span className="icon">🩺</span>
                    <h2>Validation Humaine - Médecin Traitant</h2>
                  </div>
                  <p className="subtitle">Une interruption de sécurité (Human-in-the-Loop) s'est déclenchée. Veuillez valider la pré-analyse et saisir vos directives.</p>

                  <div className="clinical-synthesis-box">
                    <h3>1. Synthèse Clinique Préliminaire</h3>
                    <p className="box-content">{status.diagnostic_summary}</p>
                  </div>

                  <div className="interim-care-box">
                    <h3>2. Recommandations de Soins Intérimaires</h3>
                    <p className="box-content">{status.interim_care}</p>
                  </div>

                  <form onSubmit={handleSubmitPhysicianReview} className="physician-form">
                    <h3>3. Décision du Médecin Traitant</h3>
                    <textarea
                      placeholder="Saisissez le traitement, ordonnance ou conduite à tenir (ex: Repos strict pendant 3 jours. Prescription de paracétamol 1g si fièvre. Surveillance...)"
                      value={physicianComment}
                      onChange={(e) => setPhysicianComment(e.target.value)}
                      rows={5}
                      disabled={loading}
                    />
                    <button type="submit" className="action-btn secondary-btn" disabled={loading}>
                      {loading ? 'Validation en cours...' : 'Approuver & Émettre le Rapport Final'}
                    </button>
                  </form>
                </div>
              )}

              {/* SCREEN 4: Final Report Display */}
              {status.status === 'completed' && (
                <div className="screen-card report-card animated-report">
                  <div className="report-badge">RAPPORT DÉFINITIF ORIENTÉ</div>
                  
                  <div className="report-disclaimer-banner">
                    ⚠️ <strong>Mention Légale :</strong> Ce système ne remplace pas une consultation médicale.
                  </div>

                  <div className="report-content">
                    {/* Render Markdown-like output simply */}
                    <div className="report-markdown">
                      <h2>Synthèse Clinique Préliminaire</h2>
                      <p>{status.diagnostic_summary}</p>

                      <h2>Recommandations de Soins Intérimaires</h2>
                      <p>{status.interim_care}</p>

                      <h2>Prescription et Directives du Médecin Traitant</h2>
                      <p className="physician-note">✍️ {status.physician_treatment}</p>
                    </div>
                  </div>

                  <div className="report-actions">
                    <button className="action-btn print-btn" onClick={() => window.print()}>
                      🖨️ Imprimer / PDF
                    </button>
                    <button className="action-btn primary-btn" onClick={initializeSession}>
                      Démarrer un nouveau cas
                    </button>
                  </div>
                </div>
              )}

            </div>
          </div>
        )}
      </main>

      {/* Styled JSX (Vanilla CSS equivalents) */}
      <style>{`
        .app-container {
          min-height: 100vh;
          display: flex;
          flex-direction: column;
          align-items: center;
          padding-bottom: 2rem;
        }
        
        .header-glass {
          width: 100%;
          background: var(--glass-bg);
          backdrop-filter: blur(12px);
          border-bottom: 1px solid var(--glass-border);
          position: sticky;
          top: 0;
          z-index: 100;
        }
        
        .header-content {
          max-width: 1200px;
          margin: 0 auto;
          padding: 1rem 2rem;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        
        .logo-section {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }
        
        .logo-icon {
          font-size: 2rem;
        }
        
        .logo-section h1 {
          font-size: 1.25rem;
          margin: 0;
          font-weight: 700;
          letter-spacing: -0.025em;
          background: linear-gradient(to right, #fff, var(--primary));
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        
        .session-badge {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-size: 0.85rem;
          color: var(--text-muted);
          background: var(--bg-tertiary);
          padding: 0.4rem 0.8rem;
          border-radius: 8px;
        }
        
        .session-id {
          font-family: monospace;
          color: var(--primary);
        }
        
        .reset-btn {
          background: none;
          border: none;
          cursor: pointer;
          font-size: 1rem;
          padding: 0;
          margin-left: 0.25rem;
          transition: var(--transition-smooth);
        }
        
        .reset-btn:hover {
          transform: rotate(180deg);
        }
        
        .main-content {
          width: 100%;
          max-width: 1200px;
          padding: 2rem;
          flex-grow: 1;
          display: flex;
          flex-direction: column;
        }
        
        .error-toast {
          background: var(--error-glow);
          border: 1px solid var(--error);
          color: #fca5a5;
          padding: 1rem;
          border-radius: 8px;
          margin-bottom: 1.5rem;
          animation: fadeIn 0.3s ease;
        }
        
        /* Onboarding styles */
        .onboarding-screen {
          text-align: center;
          max-width: 800px;
          margin: 3rem auto;
          animation: fadeIn 0.5s ease;
        }
        
        .subtitle {
          color: var(--text-muted);
          margin-bottom: 2rem;
        }
        
        .preset-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
          gap: 1.5rem;
          margin-bottom: 2rem;
        }
        
        .preset-card {
          background: var(--bg-secondary);
          border: 1px solid var(--glass-border);
          border-radius: var(--card-radius);
          padding: 1.5rem;
          cursor: pointer;
          transition: var(--transition-smooth);
          text-align: left;
        }
        
        .preset-card:hover {
          transform: translateY(-4px);
          border-color: var(--primary);
          box-shadow: 0 10px 20px rgba(6, 182, 212, 0.15);
        }
        
        .preset-card.red-card:hover {
          border-color: var(--error);
          box-shadow: 0 10px 20px rgba(239, 68, 68, 0.15);
        }
        
        .preset-icon {
          font-size: 2rem;
          margin-bottom: 1rem;
          display: block;
        }
        
        .preset-card h3 {
          margin: 0 0 0.5rem 0;
          font-size: 1.1rem;
          color: #fff;
        }
        
        .preset-card p {
          margin: 0;
          font-size: 0.85rem;
          color: var(--text-muted);
        }
        
        .divider {
          display: flex;
          align-items: center;
          text-align: center;
          margin: 2rem 0;
          color: var(--text-muted);
        }
        
        .divider::before, .divider::after {
          content: '';
          flex: 1;
          border-bottom: 1px solid var(--glass-border);
        }
        
        .divider span {
          padding: 0 1rem;
          font-size: 0.85rem;
          font-weight: 600;
        }
        
        .custom-input-box {
          background: var(--bg-secondary);
          border: 1px solid var(--glass-border);
          border-radius: var(--card-radius);
          padding: 2rem;
          text-align: left;
          margin-bottom: 2rem;
        }
        
        .custom-input-box h3 {
          margin-top: 0;
          color: #fff;
        }
        
        textarea {
          width: 100%;
          background: var(--bg-primary);
          border: 1px solid var(--glass-border);
          border-radius: 8px;
          padding: 1rem;
          color: #fff;
          font-family: inherit;
          resize: vertical;
          margin-bottom: 1.5rem;
          transition: var(--transition-smooth);
        }
        
        textarea:focus {
          outline: none;
          border-color: var(--primary);
          box-shadow: 0 0 10px rgba(6, 182, 212, 0.2);
        }
        
        .legal-disclaimer {
          display: flex;
          gap: 1rem;
          align-items: center;
          background: rgba(245, 158, 11, 0.05);
          border: 1px solid rgba(245, 158, 11, 0.2);
          padding: 1rem;
          border-radius: 8px;
          text-align: left;
        }
        
        .legal-disclaimer p {
          margin: 0;
          font-size: 0.85rem;
          color: #fcd34d;
        }
        
        .disclaimer-icon {
          font-size: 1.5rem;
        }
        
        /* Consultation Layout */
        .consultation-layout {
          display: grid;
          grid-template-columns: 280px 1fr;
          gap: 2rem;
          flex-grow: 1;
        }
        
        .sidebar-glass {
          background: var(--glass-bg);
          backdrop-filter: blur(12px);
          border: 1px solid var(--glass-border);
          border-radius: var(--card-radius);
          padding: 1.5rem;
          height: fit-content;
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
        }
        
        .sidebar-glass h3 {
          margin-top: 0;
          border-bottom: 1px solid var(--glass-border);
          padding-bottom: 0.75rem;
        }
        
        .info-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 0.9rem;
        }
        
        .info-label {
          color: var(--text-muted);
        }
        
        .status-badge {
          padding: 0.25rem 0.6rem;
          border-radius: 20px;
          font-size: 0.8rem;
          font-weight: 600;
        }
        
        .status-questioning {
          background: var(--primary-glow);
          color: var(--primary);
        }
        
        .status-waiting_physician {
          background: var(--secondary-glow);
          color: var(--secondary);
          animation: pulse-glow 2s infinite;
        }
        
        .status-completed {
          background: var(--success-glow);
          color: var(--success);
        }
        
        .progress-bar-container {
          background: var(--bg-tertiary);
          height: 6px;
          border-radius: 3px;
          overflow: hidden;
        }
        
        .progress-bar-fill {
          height: 100%;
          background: var(--primary);
          transition: var(--transition-smooth);
        }
        
        .sidebar-section h4 {
          margin: 0 0 0.5rem 0;
          color: #fff;
        }
        
        .summary-preview {
          font-size: 0.8rem;
          color: var(--text-muted);
          line-height: 1.4;
        }
        
        .interactive-area {
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
          flex-grow: 1;
        }
        
        .screen-card {
          background: var(--glass-bg);
          border: 1px solid var(--glass-border);
          border-radius: var(--card-radius);
          padding: 2rem;
          box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        }
        
        /* Chat Card styles */
        .chat-card {
          display: flex;
          flex-direction: column;
          height: 550px;
          padding: 0;
          overflow: hidden;
        }
        
        .chat-messages {
          flex-grow: 1;
          padding: 2rem;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
        }
        
        .chat-bubble-wrapper {
          display: flex;
          width: 100%;
        }
        
        .user-wrapper {
          justify-content: flex-end;
        }
        
        .agent-wrapper {
          justify-content: flex-start;
        }
        
        .chat-bubble {
          max-width: 75%;
          padding: 1rem 1.25rem;
          border-radius: 18px;
          font-size: 0.95rem;
          line-height: 1.4;
          animation: fadeIn 0.25s ease;
        }
        
        .patient-bubble {
          background: var(--primary);
          color: #0b0f19;
          border-bottom-right-radius: 4px;
          font-weight: 500;
        }
        
        .agent-bubble {
          background: var(--bg-secondary);
          color: #e2e8f0;
          border: 1px solid var(--glass-border);
          border-bottom-left-radius: 4px;
        }
        
        .chat-input-area {
          display: flex;
          padding: 1.25rem;
          background: var(--bg-secondary);
          border-top: 1px solid var(--glass-border);
          gap: 1rem;
        }
        
        .chat-input-area input {
          flex-grow: 1;
          background: var(--bg-primary);
          border: 1px solid var(--glass-border);
          border-radius: 12px;
          padding: 0.75rem 1.25rem;
          color: #fff;
          font-family: inherit;
        }
        
        .chat-input-area input:focus {
          outline: none;
          border-color: var(--primary);
        }
        
        .send-btn {
          background: var(--primary);
          color: #0b0f19;
          border: none;
          border-radius: 12px;
          padding: 0 1.5rem;
          font-weight: 600;
          cursor: pointer;
          transition: var(--transition-smooth);
        }
        
        .send-btn:hover:not(:disabled) {
          background: var(--primary-hover);
        }
        
        .send-btn:disabled {
          background: var(--bg-tertiary);
          color: var(--text-muted);
          cursor: not-allowed;
        }
        
        /* Physician Card styles */
        .physician-card {
          animation: fadeIn 0.4s ease;
        }
        
        .physician-header {
          display: flex;
          align-items: center;
          gap: 1rem;
          margin-bottom: 0.5rem;
        }
        
        .physician-header h2 {
          margin: 0;
          color: var(--secondary);
        }
        
        .clinical-synthesis-box, .interim-care-box {
          background: var(--bg-secondary);
          border: 1px solid var(--glass-border);
          border-radius: 10px;
          padding: 1.25rem;
          margin-top: 1.5rem;
        }
        
        .clinical-synthesis-box h3, .interim-care-box h3 {
          margin-top: 0;
          font-size: 1rem;
          color: #fff;
          border-bottom: 1px solid rgba(255,255,255,0.05);
          padding-bottom: 0.5rem;
        }
        
        .box-content {
          margin: 0;
          font-size: 0.9rem;
          color: var(--text-muted);
          line-height: 1.5;
        }
        
        .physician-form {
          margin-top: 2rem;
        }
        
        .physician-form h3 {
          color: #fff;
          font-size: 1.1rem;
        }
        
        /* Report Card styles */
        .report-card {
          position: relative;
          overflow: hidden;
          background: radial-gradient(circle at 100% 0%, rgba(16, 185, 129, 0.05) 0%, rgba(22, 31, 48, 0.7) 100%);
          border-color: rgba(16, 185, 129, 0.2);
        }
        
        .report-badge {
          position: absolute;
          top: 20px;
          right: 20px;
          background: var(--success-glow);
          color: var(--success);
          font-weight: 700;
          font-size: 0.75rem;
          letter-spacing: 0.1em;
          padding: 0.4rem 0.8rem;
          border-radius: 4px;
          border: 1px solid var(--success);
        }
        
        .report-disclaimer-banner {
          background: var(--error-glow);
          border: 1px solid var(--error);
          color: #fca5a5;
          padding: 1rem;
          border-radius: 8px;
          margin-bottom: 2rem;
          font-size: 0.9rem;
        }
        
        .report-markdown h2 {
          font-size: 1.2rem;
          color: #fff;
          margin-top: 1.5rem;
          border-bottom: 1px solid var(--glass-border);
          padding-bottom: 0.5rem;
        }
        
        .report-markdown p {
          font-size: 0.95rem;
          color: var(--text-muted);
          line-height: 1.6;
        }
        
        .physician-note {
          background: rgba(245, 158, 11, 0.05);
          border-left: 4px solid var(--secondary);
          padding: 1rem;
          border-radius: 0 8px 8px 0;
          color: #e2e8f0 !important;
          font-style: italic;
        }
        
        .report-actions {
          display: flex;
          gap: 1rem;
          margin-top: 3rem;
          border-top: 1px solid var(--glass-border);
          padding-top: 1.5rem;
        }
        
        /* Buttons */
        .action-btn {
          border: none;
          border-radius: 10px;
          padding: 0.75rem 1.5rem;
          font-size: 0.95rem;
          font-weight: 600;
          cursor: pointer;
          transition: var(--transition-smooth);
        }
        
        .primary-btn {
          background: var(--primary);
          color: #0b0f19;
        }
        
        .primary-btn:hover {
          background: var(--primary-hover);
          box-shadow: 0 0 15px rgba(6, 182, 212, 0.4);
        }
        
        .secondary-btn {
          background: var(--secondary);
          color: #0b0f19;
          width: 100%;
        }
        
        .secondary-btn:hover {
          background: #d97706;
          box-shadow: 0 0 15px rgba(245, 158, 11, 0.4);
        }
        
        .print-btn {
          background: var(--bg-tertiary);
          color: #fff;
          border: 1px solid var(--glass-border);
        }
        
        .print-btn:hover {
          background: #334155;
        }
        
        /* Loading dots animation */
        .loading-bubble {
          display: flex;
          align-items: center;
          gap: 4px;
          padding: 0.8rem 1.2rem;
        }
        
        .dot {
          width: 8px;
          height: 8px;
          background: var(--text-muted);
          border-radius: 50%;
          display: inline-block;
          animation: wave 1.3s linear infinite;
        }
        
        .dot:nth-child(2) { animation-delay: -1.1s; }
        .dot:nth-child(3) { animation-delay: -0.9s; }
        
        @keyframes wave {
          0%, 60%, 100% { transform: translateY(0); }
          30% { transform: translateY(-4px); }
        }
        
        @media print {
          body {
            background: #fff;
            color: #000;
          }
          .header-glass, .sidebar-glass, .report-actions, .reset-btn {
            display: none !important;
          }
          .main-content {
            padding: 0;
            margin: 0;
            max-width: 100%;
          }
          .screen-card {
            border: none !important;
            box-shadow: none !important;
            background: none !important;
            padding: 0 !important;
          }
          .report-badge {
            border: 1px solid #000 !important;
            color: #000 !important;
          }
          .report-disclaimer-banner {
            border: 1px solid #000 !important;
            color: #000 !important;
            background: #fff !important;
          }
          .physician-note {
            border-left: 4px solid #000 !important;
            background: #fff !important;
            color: #000 !important;
          }
        }
      `}</style>
    </div>
  );
}
