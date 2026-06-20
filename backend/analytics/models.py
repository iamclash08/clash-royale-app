from django.db import models
from django.conf import settings
from playerdata.models import PlayerProfile


class Report(models.Model):
    """Generated analytics report for a player."""
    profile = models.ForeignKey(
        PlayerProfile,
        on_delete=models.CASCADE,
        related_name='reports',
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reports',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # Report data stored as JSON so frontend can render it
    report_data = models.JSONField(default=dict)

    # Optional PDF file path
    pdf_file = models.FileField(
        upload_to='reports/',
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Report for {self.profile.tag} — {self.created_at:%Y-%m-%d %H:%M}'