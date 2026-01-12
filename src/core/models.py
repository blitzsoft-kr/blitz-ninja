from django.db import models


class TimestampedModel(models.Model):
    """Abstract base model with timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class MediaAsset(TimestampedModel):
    """
    Centralized storage for all user-uploaded images.
    Supports image conversion via Celery + pyvips.
    """

    uploader = models.ForeignKey(
        "user.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="media_assets",
    )
    original_key = models.CharField(max_length=500)
    converted_key = models.CharField(max_length=500, blank=True, default="")
    original_content_type = models.CharField(max_length=100)
    converted_content_type = models.CharField(max_length=100, blank=True, default="")
    original_file_size = models.PositiveIntegerField(default=0)
    converted_file_size = models.PositiveIntegerField(default=0)
    conversion_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("processing", "Processing"),
            ("completed", "Completed"),
            ("failed", "Failed"),
        ],
        default="pending",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"MediaAsset {self.pk}: {self.original_key}"

    @property
    def url(self) -> str:
        """Return converted URL if available, otherwise original."""
        from core.storage import S3Client

        key = self.converted_key or self.original_key
        return S3Client.get_url(key)


class DeviceToken(TimestampedModel):
    """
    FCM device tokens for push notifications.
    One user can have multiple devices.
    """

    user = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="device_tokens",
    )
    token = models.CharField(max_length=500, unique=True)
    device_type = models.CharField(
        max_length=10,
        choices=[
            ("ios", "iOS"),
            ("android", "Android"),
            ("web", "Web"),
        ],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"DeviceToken {self.pk}: {self.user_id} ({self.device_type})"
