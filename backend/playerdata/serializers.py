from rest_framework import serializers
from .models import PlayerProfile, BattleLog


class BattleLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = BattleLog
        fields = (
            'id', 'battle_time', 'battle_type', 'is_win',
            'crowns_earned', 'opponent_crowns', 'trophy_change',
            'deck_used', 'opponent_deck', 'arena_name',
        )


class PlayerProfileSerializer(serializers.ModelSerializer):
    recent_battles = serializers.SerializerMethodField()

    class Meta:
        model = PlayerProfile
        fields = (
            'id', 'tag', 'name', 'exp_level', 'trophies', 'best_trophies',
            'wins', 'losses', 'battle_count', 'three_crown_wins',
            'total_donations', 'clan_name', 'clan_tag', 'role',
            'arena_name', 'last_fetched', 'recent_battles',
        )

    def get_recent_battles(self, obj):
        battles = obj.battles.all()[:10]
        return BattleLogSerializer(battles, many=True).data


class PlayerProfileMinimalSerializer(serializers.ModelSerializer):
    """Lighter serializer without nested battles — for list views."""
    class Meta:
        model = PlayerProfile
        fields = (
            'id', 'tag', 'name', 'trophies', 'best_trophies',
            'wins', 'losses', 'clan_name', 'last_fetched',
        )