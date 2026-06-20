"""
Analytics engine.

Reads stored player + battle data from MySQL and produces
a structured report dict. No external API calls here — just math.
"""
from collections import Counter
from playerdata.models import PlayerProfile, BattleLog


def generate_report(profile: PlayerProfile) -> dict:
    """Build a comprehensive analytics report from stored data."""
    battles = list(profile.battles.all())

    report = {
        'player_summary': _player_summary(profile),
        'win_loss_analysis': _win_loss_analysis(profile, battles),
        'card_analysis': _card_analysis(battles),
        'battle_type_breakdown': _battle_type_breakdown(battles),
        'recent_form': _recent_form(battles),
        'trophy_analysis': _trophy_analysis(profile, battles),
    }
    return report


def _player_summary(profile: PlayerProfile) -> dict:
    total_games = profile.wins + profile.losses
    win_rate = (profile.wins / total_games * 100) if total_games > 0 else 0
    three_crown_rate = (
        (profile.three_crown_wins / profile.wins * 100)
        if profile.wins > 0 else 0
    )
    return {
        'name': profile.name,
        'tag': profile.tag,
        'level': profile.exp_level,
        'trophies': profile.trophies,
        'best_trophies': profile.best_trophies,
        'clan': profile.clan_name or 'No Clan',
        'total_games': total_games,
        'win_rate': round(win_rate, 1),
        'three_crown_rate': round(three_crown_rate, 1),
        'total_donations': profile.total_donations,
    }


def _win_loss_analysis(profile: PlayerProfile, battles: list) -> dict:
    if not battles:
        return {'message': 'No battle data available yet.'}

    wins = [b for b in battles if b.is_win]
    losses = [b for b in battles if not b.is_win]

    avg_crowns_win = (
        sum(b.crowns_earned for b in wins) / len(wins)
        if wins else 0
    )
    avg_crowns_loss = (
        sum(b.opponent_crowns for b in losses) / len(losses)
        if losses else 0
    )
    avg_trophy_gain = (
        sum(b.trophy_change for b in wins if b.trophy_change > 0)
        / max(len([b for b in wins if b.trophy_change > 0]), 1)
    )

    return {
        'battles_analyzed': len(battles),
        'wins': len(wins),
        'losses': len(losses),
        'recent_win_rate': round(len(wins) / len(battles) * 100, 1),
        'avg_crowns_per_win': round(avg_crowns_win, 2),
        'avg_crowns_conceded_per_loss': round(avg_crowns_loss, 2),
        'avg_trophy_gain_per_win': round(avg_trophy_gain, 1),
        'three_crown_wins': sum(1 for b in wins if b.crowns_earned == 3),
    }


def _card_analysis(battles: list) -> dict:
    if not battles:
        return {'message': 'No battle data available yet.'}

    card_wins = Counter()
    card_total = Counter()

    for b in battles:
        for card in b.deck_used:
            card_total[card] += 1
            if b.is_win:
                card_wins[card] += 1

    # Most used cards
    most_used = card_total.most_common(8)

    # Win rate per card (only cards used 3+ times)
    card_win_rates = {}
    for card, total in card_total.items():
        if total >= 3:
            card_win_rates[card] = {
                'times_used': total,
                'wins': card_wins[card],
                'win_rate': round(card_wins[card] / total * 100, 1),
            }

    # Sort by win rate
    best_cards = sorted(
        card_win_rates.items(),
        key=lambda x: x[1]['win_rate'],
        reverse=True,
    )[:8]

    worst_cards = sorted(
        card_win_rates.items(),
        key=lambda x: x[1]['win_rate'],
    )[:5]

    return {
        'most_used': [{'card': c, 'count': n} for c, n in most_used],
        'best_performing': [
            {'card': c, **stats} for c, stats in best_cards
        ],
        'worst_performing': [
            {'card': c, **stats} for c, stats in worst_cards
        ],
    }


def _battle_type_breakdown(battles: list) -> dict:
    if not battles:
        return {'message': 'No battle data available yet.'}

    types = Counter()
    type_wins = Counter()

    for b in battles:
        types[b.battle_type] += 1
        if b.is_win:
            type_wins[b.battle_type] += 1

    breakdown = []
    for bt, count in types.most_common():
        breakdown.append({
            'type': bt,
            'total': count,
            'wins': type_wins[bt],
            'win_rate': round(type_wins[bt] / count * 100, 1),
        })
    return {'breakdown': breakdown}


def _recent_form(battles: list) -> dict:
    """Analyze the last 10 battles for current momentum."""
    recent = battles[:10]
    if not recent:
        return {'message': 'No recent battles.'}

    wins = sum(1 for b in recent if b.is_win)
    streak = 0
    streak_type = 'win' if recent[0].is_win else 'loss'
    for b in recent:
        if b.is_win == (streak_type == 'win'):
            streak += 1
        else:
            break

    return {
        'last_10_wins': wins,
        'last_10_losses': 10 - wins,
        'last_10_win_rate': round(wins / len(recent) * 100, 1),
        'current_streak': streak,
        'streak_type': streak_type,
        'form': ''.join('W' if b.is_win else 'L' for b in recent),
    }


def _trophy_analysis(profile: PlayerProfile, battles: list) -> dict:
    trophy_battles = [b for b in battles if b.trophy_change != 0]
    if not trophy_battles:
        return {
            'current': profile.trophies,
            'best': profile.best_trophies,
            'message': 'No trophy change data in battles.',
        }

    total_change = sum(b.trophy_change for b in trophy_battles)
    return {
        'current': profile.trophies,
        'best': profile.best_trophies,
        'gap_to_best': profile.best_trophies - profile.trophies,
        'net_trophy_change': total_change,
        'avg_change_per_battle': round(total_change / len(trophy_battles), 1),
    }