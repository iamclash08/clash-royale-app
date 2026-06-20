from django.db import models
from django.conf import settings


class PlayerProfile(models.Model):
    """
    Cached snapshot of a player's Clash Royale profile.
    Updated every time someone fetches this tag.
    """
    tag = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    exp_level = models.IntegerField(default=1)
    trophies = models.IntegerField(default=0)
    best_trophies = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    battle_count = models.IntegerField(default=0)
    three_crown_wins = models.IntegerField(default=0)
    total_donations = models.IntegerField(default=0)
    clan_name = models.CharField(max_length=100, blank=True, default='')
    clan_tag = models.CharField(max_length=20, blank=True, default='')
    role = models.CharField(max_length=50, blank=True, default='')
    arena_name = models.CharField(max_length=100, blank=True, default='')

    # Store the full API response for analytics to parse later
    raw_data = models.JSONField(default=dict)

    # Track who searched and when
    last_fetched = models.DateTimeField(auto_now=True)
    fetched_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='searched_profiles',
    )

    class Meta:
        ordering = ['-last_fetched']

    def __str__(self):
        return f'{self.name} ({self.tag})'


class BattleLog(models.Model):
    """
    Individual battle record linked to a player profile.
    """
    profile = models.ForeignKey(
        PlayerProfile,
        on_delete=models.CASCADE,
        related_name='battles',
    )
    battle_time = models.DateTimeField()
    battle_type = models.CharField(max_length=50)
    is_win = models.BooleanField(default=False)
    crowns_earned = models.IntegerField(default=0)
    opponent_crowns = models.IntegerField(default=0)
    trophy_change = models.IntegerField(default=0)
    deck_used = models.JSONField(default=list)      # list of card names
    opponent_deck = models.JSONField(default=list)
    arena_name = models.CharField(max_length=100, blank=True, default='')
    raw_data = models.JSONField(default=dict)

    class Meta:
        ordering = ['-battle_time']
        unique_together = ('profile', 'battle_time', 'battle_type')

    def __str__(self):
        result = 'W' if self.is_win else 'L'
        return f'{self.profile.tag} | {result} | {self.battle_time}'