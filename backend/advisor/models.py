from django.db import models
from django.conf import settings
from playerdata.models import PlayerProfile


class AISuggestion(models.Model):
    """Cached AI-generated strategy suggestion for a player."""
    profile = models.ForeignKey(
        PlayerProfile,
        on_delete=models.CASCADE,
        related_name='suggestions',
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='suggestions',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    prompt_used = models.TextField(blank=True, default='')
    suggestion = models.TextField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'AI tip for {self.profile.tag} — {self.created_at:%Y-%m-%d %H:%M}'