from django.db import models

from core.models import TimestampedModel


class Notice(TimestampedModel):
    """
    Notice/Announcement model with rich content support.

    - thumbnail: Single image for list/preview display
    - content: HTML content with embedded images (from rich editor)
    """

    author = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="notices",
    )
    title = models.CharField(max_length=255)
    thumbnail = models.ForeignKey(
        "core.MediaAsset",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notice_thumbnails",
    )
    content = models.TextField(
        help_text="HTML content from rich editor. Images are embedded as URLs.",
    )
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def thumbnail_url(self) -> str | None:
        """Get thumbnail URL if available."""
        return self.thumbnail.url if self.thumbnail else None
