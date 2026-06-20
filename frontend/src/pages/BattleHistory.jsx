import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

function BattleHistory() {
  const { user } = useAuth();
  const [tag, setTag] = useState(user?.player_tag || '');
  const [battles, setBattles] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchBattles = async (e) => {
    e.preventDefault();
    if (!tag.trim()) return;

    setLoading(true);
    setError('');

    try {
      const cleanTag = tag.trim().replace('#', '');

      // Fetch profile first (required before battles)
      await api.get(`/players/${cleanTag}/`);

      // Then fetch battles
      const res = await api.get(`/players/${cleanTag}/battles/`);
      setBattles(res.data.battles);
      setStats({
        new_saved: res.data.new_battles_saved,
        total: res.data.total_battles,
      });
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to fetch battles.');
      setBattles([]);
    } finally {
      setLoading(false);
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
      <h1>Battle History</h1>

      <form onSubmit={fetchBattles} className="search-form">
        <input
          type="text"
          value={tag}
          onChange={(e) => setTag(e.target.value)}
          placeholder="Enter player tag"
          className="search-input"
        />
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? 'Fetching...' : 'Load Battles'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {stats && (
        <div className="battle-stats-bar">
          <span>{stats.total} total battles stored</span>
          <span>{stats.new_saved} new battles saved</span>
        </div>
      )}

      <div className="battles-list">
        {battles.map((battle) => (
          <div
            key={battle.id}
            className={`battle-card ${battle.is_win ? 'win' : 'loss'}`}
          >
            <div className="battle-card-header">
              <span className={`battle-result ${battle.is_win ? 'win' : 'loss'}`}>
                {battle.is_win ? 'VICTORY' : 'DEFEAT'}
              </span>
              <span className="battle-type">{battle.battle_type}</span>
              <span className="battle-time">{formatDate(battle.battle_time)}</span>
            </div>

            <div className="battle-card-body">
              <div className="crowns">
                <span className="crowns-player">
                  {battle.crowns_earned} ★
                </span>
                <span className="crowns-vs">vs</span>
                <span className="crowns-opponent">
                  {battle.opponent_crowns} ★
                </span>
              </div>

              {battle.trophy_change !== 0 && (
                <span
                  className={`trophy-change ${battle.trophy_change > 0 ? 'positive' : 'negative'}`}
                >
                  {battle.trophy_change > 0 ? '+' : ''}
                  {battle.trophy_change}
                </span>
              )}
            </div>

            <div className="battle-deck">
              {battle.deck_used.map((card, i) => (
                <span key={i} className="deck-card">
                  {card}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default BattleHistory;