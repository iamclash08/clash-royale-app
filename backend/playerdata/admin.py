from django.contrib import admin
from .models import PlayerProfile, BattleLog


@admin.register(PlayerProfile)
class PlayerProfileAdmin(admin.ModelAdmin):
    list_display = ('tag', 'name', 'trophies', 'wins', 'losses', 'last_fetched')
    search_fields = ('tag', 'name')
    list_filter = ('arena_name',)


@admin.register(BattleLog)
class BattleLogAdmin(admin.ModelAdmin):
    list_display = ('profile', 'battle_type', 'is_win', 'crowns_earned', 'battle_time')
    list_filter = ('is_win', 'battle_type')