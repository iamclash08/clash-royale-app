from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user — extends Django's default with a Clash Royale player tag.
    Using AbstractUser so we keep username/email/password out of the box
    and can add fields later without painful migrations.
    """
    player_tag = models.CharField(
        max_length=20,
        blank=True,
        default='',
        help_text='Default Clash Royale player tag (without #)',
    )

    def __str__(self):
        return self.username