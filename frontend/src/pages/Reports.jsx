import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

function Reports() {
  const { user } = useAuth();
  const [tag, setTag] = useState(user?.player_tag || '');
  const [reports, setReports] = useState([]);
  const [activeReport, setActiveReport] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  // Load existing reports on mount
  useEffect(() => {
    loadReports();
  }, []);

  const loadReports = async () => {
    try {
      const res = await api.get('/analytics/reports/');
      setReports(res.data);
    } catch {
      // Silently fail — might be first time
    }
  };

  const generateReport = async (e) => {
    e.preventDefault();
    if (!tag.trim()) return;

    setGenerating(true);
    setError('');

    try {
      const cleanTag = tag.trim().replace('#', '');

      // Ensure player data exists
      await api.get(`/players/${cleanTag}/`);
      await api.get(`/players/${cleanTag}/battles/`);

      // Generate report
      const res = await api.post(`/analytics/${cleanTag}/report/`);
      setActiveReport(res.data);
      await loadReports(); // Refresh the list
    } catch (err) {
      setError(
        err.response?.data?.error || 'Failed to generate report.'
      );
    } finally {
      setGenerating(false);
    }
  };

  const viewReport = async (reportId) => {
    try {
      const res = await api.get(`/analytics/reports/${reportId}/`);
      setActiveReport(res.data);
    } catch {
      setError('Failed to load report.');
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="page-container">
      <h1>Analytics Reports</h1>

      <form onSubmit={generateReport} className="search-form">
        <input
          type="text"
          value={tag}
          onChange={(e) => setTag(e.target.value)}
          placeholder="Enter player tag"
          className="search-input"
        />
        <button type="submit" className="btn-primary" disabled={generating}>
          {generating ? 'Generating...' : 'Generate Report'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {/* Previous Reports List */}
      {reports.length > 0 && (
        <div className="section-card">
          <h3>Previous Reports</h3>
          <div className="reports-list">
            {reports.map((r) => (
              <div
                key={r.id}
                className="report-list-item"
                onClick={() => viewReport(r.id)}
              >
                <span className="report-player">{r.player_name} (#{r.player_tag})</span>
                <span className="report-date">{formatDate(r.created_at)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Active Report Display */}
      {activeReport && activeReport.report_data && (
        <div className="report-display">
          <h2>
            Report: {activeReport.player_name} (#{activeReport.player_tag})
          </h2>

          {/* Player Summary */}
          {activeReport.report_data.player_summary && (
            <div className="section-card">
              <h3>Player Summary</h3>
              <div className="stats-grid">
                {Object.entries(activeReport.report_data.player_summary).map(
                  ([key, value]) => (
                    <div key={key} className="stat-card">
                      <span className="stat-label">
                        {key.replace(/_/g, ' ')}
                      </span>
                      <span className="stat-value">
                        {typeof value === 'number' && key.includes('rate')
                          ? `${value}%`
                          : value}
                      </span>
                    </div>
                  )
                )}
              </div>
            </div>
          )}

          {/* Win/Loss Analysis */}
          {activeReport.report_data.win_loss_analysis &&
            !activeReport.report_data.win_loss_analysis.message && (
              <div className="section-card">
                <h3>Win/Loss Analysis</h3>
                <div className="stats-grid">
                  {Object.entries(
                    activeReport.report_data.win_loss_analysis
                  ).map(([key, value]) => (
                    <div key={key} className="stat-card">
                      <span className="stat-label">
                        {key.replace(/_/g, ' ')}
                      </span>
                      <span className="stat-value">{value}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

          {/* Card Analysis */}
          {activeReport.report_data.card_analysis &&
            !activeReport.report_data.card_analysis.message && (
              <div className="section-card">
                <h3>Card Analysis</h3>

                {activeReport.report_data.card_analysis.best_performing && (
                  <>
                    <h4>Best Performing Cards</h4>
                    <div className="card-analysis-grid">
                      {activeReport.report_data.card_analysis.best_performing.map(
                        (card, i) => (
                          <div key={i} className="card-analysis-item good">
                            <span className="card-name">{card.card}</span>
                            <span className="card-stat">
                              {card.win_rate}% WR ({card.times_used} games)
                            </span>
                          </div>
                        )
                      )}
                    </div>
                  </>
                )}

                {activeReport.report_data.card_analysis.worst_performing && (
                  <>
                    <h4>Worst Performing Cards</h4>
                    <div className="card-analysis-grid">
                      {activeReport.report_data.card_analysis.worst_performing.map(
                        (card, i) => (
                          <div key={i} className="card-analysis-item bad">
                            <span className="card-name">{card.card}</span>
                            <span className="card-stat">
                              {card.win_rate}% WR ({card.times_used} games)
                            </span>
                          </div>
                        )
                      )}
                    </div>
                  </>
                )}
              </div>
            )}

          {/* Recent Form */}
          {activeReport.report_data.recent_form &&
            !activeReport.report_data.recent_form.message && (
              <div className="section-card">
                <h3>Recent Form</h3>
                <div className="form-display">
                  <p>
                    Last 10: {activeReport.report_data.recent_form.last_10_wins}W -{' '}
                    {activeReport.report_data.recent_form.last_10_losses}L
                  </p>
                  <div className="form-streak">
                    {activeReport.report_data.recent_form.form
                      .split('')
                      .map((r, i) => (
                        <span
                          key={i}
                          className={`form-dot ${r === 'W' ? 'win' : 'loss'}`}
                        >
                          {r}
                        </span>
                      ))}
                  </div>
                  <p>
                    Current streak:{' '}
                    {activeReport.report_data.recent_form.current_streak}{' '}
                    {activeReport.report_data.recent_form.streak_type}
                  </p>
                </div>
              </div>
            )}
        </div>
      )}
    </div>
  );
}

export default Reports;