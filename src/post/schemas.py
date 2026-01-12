from datetime import datetime

from ninja import Schema

# === Request Schemas ===


class PostCreateIn(Schema):
    title: str
    content: str
    image_ids: list[int] = []
    is_published: bool = False


class PostUpdateIn(Schema):
    title: str | None = None
    content: str | None = None
    image_ids: list[int] | None = None
    is_published: bool | None = None


# === Response Schemas ===


class MediaAssetOut(Schema):
    id: int
    url: str


class PostOut(Schema):
    id: int
    title: str
    content: str
    images: list[MediaAssetOut]
    is_published: bool
    created_at: datetime
    updated_at: datetime
