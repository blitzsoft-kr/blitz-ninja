from datetime import datetime

from ninja import Schema

# === Request Schemas ===


class NoticeCreateIn(Schema):
    title: str
    thumbnail_id: int | None = None
    content: str  # HTML content
    is_published: bool = False


class NoticeUpdateIn(Schema):
    title: str | None = None
    thumbnail_id: int | None = None
    content: str | None = None
    is_published: bool | None = None


# === Response Schemas ===


class NoticeOut(Schema):
    id: int
    title: str
    thumbnail_url: str | None
    content: str
    is_published: bool
    created_at: datetime
    updated_at: datetime


class NoticeListOut(Schema):
    """Lighter schema for list view (without full content)."""

    id: int
    title: str
    thumbnail_url: str | None
    is_published: bool
    created_at: datetime
