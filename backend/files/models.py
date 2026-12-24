import secrets
from django.conf import settings
from django.db import models


def generate_share_token() -> str:
    return secrets.token_urlsafe(24)


class StoredFile(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="files",
    )
    original_name = models.CharField(max_length=255)
    size = models.BigIntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)
    last_downloaded_at = models.DateTimeField(null=True, blank=True)
    comment = models.TextField(blank=True, default="")
    storage_path = models.CharField(max_length=500, unique=True)
    share_token = models.CharField(
        max_length=64,
        unique=True,
        default=generate_share_token,
    )

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return self.original_name
