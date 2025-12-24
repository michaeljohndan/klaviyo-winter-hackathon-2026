import { useState } from 'react';
import { analyzeCampaigns } from './lib/api';
import CampaignDashboard from './components/CampaignDashboard';
import './App.css';

function App() {
  const [klaviyoKey, setKlaviyoKey] = useState('');
  const [aiKey, setAiKey] = useState('');
  const [aiProvider, setAiProvider] = useState('groq');
  const [campaignLimit, setCampaignLimit] = useState(10);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [results, setResults] = useState(null);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const data = await analyzeCampaigns(klaviyoKey, aiKey, aiProvider, campaignLimit);
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDemoMode = async () => {
    setError(null);
    setLoading(true);

    try {
      // Call demo endpoint
      const response = await fetch('http://localhost:8000/api/demo');
      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError('Demo mode failed: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResults(null);
    setError(null);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="brand">
            <div className="brand-mark">K</div>
            <div className="brand-text">
              <h1 className="brand-title">Campaign Analyzer</h1>
              <p className="brand-subtitle">AI-Powered Performance Insights</p>
            </div>
          </div>
          {results && (
            <button onClick={handleReset} className="btn-secondary">
              New Analysis
            </button>
          )}
        </div>
      </header>

      <main className="main">
        {!results ? (
          /* Setup Form */
          <div className="setup-container">
            <div className="setup-hero">
              <h2 className="setup-title">
                Unlock the Story Behind Your Campaigns
              </h2>
              <p className="setup-description">
                Analyze your Klaviyo email campaigns with AI to discover what's working, 
                what's not, and how to improve your next send.
              </p>
            </div>

            <form onSubmit={handleAnalyze} className="setup-form">
              <div className="form-section">
                <label className="form-label">
                  <span className="label-text">Klaviyo API Key</span>
                  <span className="label-hint">Private API key from Klaviyo Settings</span>
                </label>
                <input
                  type="password"
                  value={klaviyoKey}
                  onChange={(e) => setKlaviyoKey(e.target.value)}
                  placeholder="pk_••••••••••••••••"
                  className="form-input"
                  required
                />
              </div>

              <div className="form-section">
                <label className="form-label">
                  <span className="label-text">AI Provider</span>
                  <span className="label-hint">Choose your AI service</span>
                </label>
                <select
                  value={aiProvider}
                  onChange={(e) => setAiProvider(e.target.value)}
                  className="form-input"
                >
                  <option value="groq">Groq (FREE - Recommended)</option>
                </select>
              </div>

              <div className="form-section">
                <label className="form-label">
                  <span className="label-text">
                    {aiProvider === 'groq' && 'Groq API Key'}
                    {/* {aiProvider === 'openai' && 'OpenAI API Key'}
                    {aiProvider === 'claude' && 'Anthropic API Key'} */}
                  </span>
                  <span className="label-hint">
                    {aiProvider === 'groq' && 'Get free key at console.groq.com'}
                    {aiProvider === 'openai' && 'From platform.openai.com'}
                    {aiProvider === 'claude' && 'From console.anthropic.com'}
                  </span>
                </label>
                <input
                  type="password"
                  value={aiKey}
                  onChange={(e) => setAiKey(e.target.value)}
                  placeholder={
                    aiProvider === 'groq' ? 'gsk_••••••••••••••••' :
                    aiProvider === 'openai' ? 'sk-••••••••••••••••' :
                    'sk-ant-••••••••••••••••'
                  }
                  className="form-input"
                  required
                />
              </div>

              <div className="form-section">
                <label className="form-label">
                  <span className="label-text">Campaigns to Analyze</span>
                  <span className="label-hint">Recent sent campaigns</span>
                </label>
                <input
                  type="number"
                  value={campaignLimit}
                  onChange={(e) => setCampaignLimit(parseInt(e.target.value))}
                  min="5"
                  max="20"
                  className="form-input"
                />
              </div>

              {error && (
                <div className="error-message">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <circle cx="10" cy="10" r="9" stroke="currentColor" strokeWidth="1.5"/>
                    <path d="M10 6v4m0 4h.01" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                  </svg>
                  <span>{error}</span>
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="btn-primary"
              >
                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Analyzing Campaigns...
                  </>
                ) : (
                  'Analyze Campaigns'
                )}
              </button>

              <div className="divider">
                <span>OR</span>
              </div>

              <button
                type="button"
                onClick={handleDemoMode}
                disabled={loading}
                className="btn-demo"
              >
                {loading ? (
                  <>
                    <span className="spinner"></span>
                    Loading Demo...
                  </>
                ) : (
                  <>
                    🎭 View Demo with Sample Data
                  </>
                )}
              </button>

              <div className="setup-footer">
                <p className="footer-note">
                  Your API keys are used only for this analysis and are not stored.
                </p>
                <p className="footer-note">
                  Demo mode uses realistic sample data - no API keys required!
                </p>
              </div>
            </form>
          </div>
        ) : (
          /* Results Dashboard */
          <CampaignDashboard data={results} />
        )}
      </main>

      {/* Footer */}
      <footer className="footer">
        <p>Built for Klaviyo Winter 2026 Hackathon</p>
      </footer>
    </div>
  );
}

export default App;
