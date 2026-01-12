from django.db import models

from core.models import TimestampedModel


class Post(TimestampedModel):
    """Blog post model."""

    author = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="posts",
    )
    title = models.CharField(max_length=255)
    content = models.TextField()
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class PostImage(TimestampedModel):
    """Junction model: Post -> MediaAsset (one-to-many)."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="images",
    )
    media_asset = models.ForeignKey(
        "core.MediaAsset",
        on_delete=models.CASCADE,
        related_name="post_images",
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "created_at"]
        unique_together = [["post", "media_asset"]]

    def __str__(self):
        return f"PostImage {self.pk}: Post {self.post_id}"
