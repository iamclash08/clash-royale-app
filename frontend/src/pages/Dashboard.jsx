import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

function Dashboard() {
  const { user } = useAuth();
  const [tag, setTag] = useState(user?.player_tag || '');
  const [player, setPlayer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchPlayer = async (e) => {
    e.preventDefault();
    if (!tag.trim()) return;

    setLoading(true);
    setError('');

    try {
      const cleanTag = tag.trim().replace('#', '');
      const res = await api.get(`/players/${cleanTag}/`);
      setPlayer(res.data);
    } catch (err) {
      setError(
        err.response?.data?.error || 'Failed to fetch player. Check the tag.'
      );
      setPlayer(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <h1>Player Dashboard</h1>

      <form onSubmit={fetchPlayer} className="search-form">
        <input
          type="text"
          value={tag}
          onChange={(e) => setTag(e.target.value)}
          placeholder="Enter player tag (e.g. 2YQLR0GYL)"
          className="search-input"
        />
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Fetching...' : 'Search'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {player && (
        <div className="player-dashboard">
          {/* Player Header */}
          <div className="player-header">
            <h2>{player.name}</h2>
            <p className="player-tag">#{player.tag}</p>
            <p className="player-clan">{player.clan_name || 'No Clan'}</p>
          </div>

          {/* Core Stats */}
          <div className="stats-grid">
            <div className="stat-card">
              <span className="stat-label">Trophies</span>
              <span className="stat-value">{player.trophies}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Best Trophies</span>
              <span className="stat-value">{player.best_trophies}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Level</span>
              <span className="stat-value">{player.exp_level}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Wins</span>
              <span className="stat-value">{player.wins}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Losses</span>
              <span className="stat-value">{player.losses}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Win Rate</span>
              <span className="stat-value">
                {player.wins + player.losses > 0
                  ? (
                      (player.wins / (player.wins + player.losses)) *
                      100
                    ).toFixed(1)
                  : 0}
                %
              </span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Total Battles</span>
              <span className="stat-value">{player.battle_count}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Donations</span>
              <span className="stat-value">{player.total_donations}</span>
            </div>
          </div>

          {/* Recent Battles Preview */}
          {player.recent_battles && player.recent_battles.length > 0 && (
            <div className="section-card">
              <h3>Recent Battles</h3>
              <div className="battles-preview">
                {player.recent_battles.map((battle) => (
                  <div
                    key={battle.id}
                    className={`battle-chip ${battle.is_win ? 'win' : 'loss'}`}
                  >
                    {battle.is_win ? 'W' : 'L'}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Dashboard;