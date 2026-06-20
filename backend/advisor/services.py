"""
AI advisor engine.

Builds context-rich prompts from player data and sends them to
NVIDIA's free API tier for strategy suggestions.
"""
import requests
from django.conf import settings
from playerdata.models import PlayerProfile


NVIDIA_API_URL = 'https://integrate.api.nvidia.com/v1/chat/completions'


def build_player_context(profile: PlayerProfile) -> str:
    """Build a detailed text summary of the player for the AI prompt."""
    total_games = profile.wins + profile.losses
    win_rate = round(profile.wins / total_games * 100, 1) if total_games else 0

    battles = list(profile.battles.all()[:25])

    # Recent deck usage
    deck_summary = ''
    if battles:
        recent_wins = sum(1 for b in battles[:10] if b.is_win)
        recent_decks = [', '.join(b.deck_used) for b in battles[:5] if b.deck_used]
        deck_summary = f"""
Recent 10 battles win rate: {recent_wins}/10
Last 5 decks used:
{chr(10).join(f'  - {d}' for d in recent_decks)}
"""

    context = f"""
Player: {profile.name} (Tag: #{profile.tag})
Level: {profile.exp_level}
Current Trophies: {profile.trophies}
Best Trophies: {profile.best_trophies}
Arena: {profile.arena_name}
Clan: {profile.clan_name or 'No Clan'}
Total Wins: {profile.wins} | Losses: {profile.losses}
Overall Win Rate: {win_rate}%
Three Crown Wins: {profile.three_crown_wins}
Total Battles: {profile.battle_count}
Total Donations: {profile.total_donations}
{deck_summary}
"""
    return context.strip()


def build_prompt(profile: PlayerProfile) -> str:
    """Construct the full prompt for the AI model."""
    context = build_player_context(profile)

    return f"""You are a professional Clash Royale coach and analyst.
Based on the following player data, provide specific and actionable advice.

{context}

Please provide:
1. DECK SUGGESTIONS: Based on their recent card usage and win rates, suggest which cards to focus on upgrading and which to swap out. Be specific about card names.
2. STRATEGY TIPS: Based on their trophy range and arena, give 3-4 specific gameplay strategies they should use.
3. IMPROVEMENT AREAS: Identify weaknesses (e.g. low 3-crown rate means they might struggle to close games) and how to fix them.
4. UPGRADE PRIORITY: Which cards should they invest gold/wildcards in first and why.
5. OVERALL ASSESSMENT: Rate their account strength and what milestones to aim for next.

Be concise but specific. Use actual card names and strategies, not generic advice."""


def get_ai_suggestion(profile: PlayerProfile) -> tuple[str, str]:
    """
    Send player data to NVIDIA API and get strategy suggestions.
    Returns (suggestion_text, prompt_used).
    """
    prompt = build_prompt(profile)

    headers = {
        'Authorization': f'Bearer {settings.NVIDIA_API_KEY}',
        'Content-Type': 'application/json',
    }

    payload = {
        'model': 'meta/llama-3.1-8b-instruct',
        'messages': [
            {
                'role': 'system',
                'content': 'You are an expert Clash Royale analyst. Give specific, data-driven advice.',
            },
            {
                'role': 'user',
                'content': prompt,
            },
        ],
        'temperature': 0.7,
        'max_tokens': 1024,
    }

    resp = requests.post(
        NVIDIA_API_URL,
        headers=headers,
        json=payload,
        timeout=30,
    )
    resp.raise_for_status()

    data = resp.json()
    suggestion = data['choices'][0]['message']['content']
    return suggestion, prompt