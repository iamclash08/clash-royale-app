import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

function Advisor() {
  const { user } = useAuth();
  const [tag, setTag] = useState(user?.player_tag || '');
  const [suggestion, setSuggestion] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const getSuggestion = async (e) => {
    e.preventDefault();
    if (!tag.trim()) return;

    setLoading(true);
    setError('');

    try {
      const cleanTag = tag.trim().replace('#', '');

      // Ensure player data exists
      await api.get(`/players/${cleanTag}/`);
      await api.get(`/players/${cleanTag}/battles/`);

      // Get AI suggestion
      const res = await api.post(`/advisor/${cleanTag}/suggest/`);
      setSuggestion(res.data);
      loadHistory(cleanTag);
    } catch (err) {
      setError(
        err.response?.data?.error || 'Failed to get AI suggestion.'
      );
    } finally {
      setLoading(false);
    }
  };

  const loadHistory = async (cleanTag) => {
    try {
      const res = await api.get(`/advisor/${cleanTag}/suggestions/`);
      setHistory(res.data);
    } catch {
      // Silently fail
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="page-container">
      <h1>AI Strategy Advisor</h1>
      <p className="page-subtitle">
        Get personalized card and strategy suggestions powered by AI
      </p>

      <form onSubmit={getSuggestion} className="search-form">
        <input
          type="text"
          value={tag}
          onChange={(e) => setTag(e.target.value)}
          placeholder="Enter player tag"
          className="search-input"
        />
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Analyzing...' : 'Get AI Suggestions'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {loading && (
        <div className="loading-card">
          <p>AI is analyzing your gameplay data...</p>
          <p>This may take 10-15 seconds.</p>
        </div>
      )}

      {suggestion && (
        <div className="section-card ai-suggestion">
          <h3>AI Analysis for {suggestion.player_name}</h3>
          <div className="suggestion-content">
            {suggestion.suggestion.split('\n').map((line, i) => (
              <p key={i}>{line}</p>
            ))}
          </div>
          <p className="suggestion-time">{formatDate(suggestion.created_at)}</p>
        </div>
      )}

      {history.length > 1 && (
        <div className="section-card">
          <h3>Previous Suggestions</h3>
          {history.slice(1).map((item) => (
            <div
              key={item.id}
              className="history-item"
              onClick={() => setSuggestion(item)}
            >
              <span>{formatDate(item.created_at)}</span>
              <span>{item.suggestion.substring(0, 100)}...</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default Advisor;