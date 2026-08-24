from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extends the auth user with a Hebrew name. Identity otherwise stays hidden."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    hebrew_name = models.CharField(max_length=120)

    def __str__(self):
        return self.hebrew_name
