"""
Clash Royale API client.

All external API calls live here — views never touch `requests` directly.
This makes the code testable and keeps the API key usage in one place.
"""
import requests
from datetime import datetime, timezone as dt_timezone
from django.conf import settings
from django.utils import timezone

BASE_URL = 'https://api.clashroyale.com/v1'


def _headers():
    return {'Authorization': f'Bearer {settings.CLASH_ROYALE_KEY}'}


def _clean_tag(tag: str) -> str:
    """Ensure tag has # prefix for API and strip whitespace."""
    tag = tag.strip().upper()
    if not tag.startswith('#'):
        tag = '#' + tag
    return tag


def _url_tag(tag: str) -> str:
    """URL-encode the # as %23."""
    return _clean_tag(tag).replace('#', '%23')


def fetch_player_profile(tag: str) -> dict:
    """
    Fetch player profile from Clash Royale API.
    Returns the parsed JSON dict or raises an exception.
    """
    url = f'{BASE_URL}/players/{_url_tag(tag)}'
    resp = requests.get(url, headers=_headers(), timeout=10)
    resp.raise_for_status()
    return resp.json()


def fetch_battle_log(tag: str) -> list:
    """
    Fetch player's recent battle log (last 25 battles).
    Returns a list of battle dicts.
    """
    url = f'{BASE_URL}/players/{_url_tag(tag)}/battlelog'
    resp = requests.get(url, headers=_headers(), timeout=10)
    resp.raise_for_status()
    return resp.json()


def parse_profile_data(data: dict) -> dict:
    """Extract model-ready fields from the raw API response."""
    clan = data.get('clan', {})
    arena = data.get('arena', {})
    return {
        'name': data.get('name', ''),
        'exp_level': data.get('expLevel', 1),
        'trophies': data.get('trophies', 0),
        'best_trophies': data.get('bestTrophies', 0),
        'wins': data.get('wins', 0),
        'losses': data.get('losses', 0),
        'battle_count': data.get('battleCount', 0),
        'three_crown_wins': data.get('threeCrownWins', 0),
        'total_donations': data.get('totalDonations', 0),
        'clan_name': clan.get('name', ''),
        'clan_tag': clan.get('tag', '').lstrip('#'),
        'role': data.get('role', ''),
        'arena_name': arena.get('name', ''),
        'raw_data': data,
    }


def parse_battle_time(time_str: str) -> datetime:
    """Parse Clash Royale's battle time format: 20250615T123456.000Z"""
    try:
        dt = datetime.strptime(time_str, '%Y%m%dT%H%M%S.%fZ')
        return dt.replace(tzinfo=datetime.now().astimezone().tzinfo.__class__(0))
    except (ValueError, TypeError):
        return timezone.now()


def parse_battle_entry(battle: dict, player_tag: str) -> dict:
    """Extract model-ready fields from a single battle log entry."""
    clean_tag = _clean_tag(player_tag)

    # Figure out which side is our player
    team = battle.get('team', [{}])
    opponent = battle.get('opponent', [{}])

    player_side = team[0] if team else {}
    opponent_side = opponent[0] if opponent else {}

    player_crowns = player_side.get('crowns', 0)
    opp_crowns = opponent_side.get('crowns', 0)

    # Extract deck card names
    player_deck = [
        card.get('name', 'Unknown')
        for card in player_side.get('cards', [])
    ]
    opp_deck = [
        card.get('name', 'Unknown')
        for card in opponent_side.get('cards', [])
    ]

    return {
        'battle_time': parse_battle_time(battle.get('battleTime', '')),
        'battle_type': battle.get('type', 'unknown'),
        'is_win': player_crowns > opp_crowns,
        'crowns_earned': player_crowns,
        'opponent_crowns': opp_crowns,
        'trophy_change': player_side.get('trophyChange', 0),
        'deck_used': player_deck,
        'opponent_deck': opp_deck,
        'arena_name': battle.get('arena', {}).get('name', ''),
        'raw_data': battle,
    }