from ninja import Schema


class PresignRequestIn(Schema):
    """Request presigned URL for image upload."""

    extension: str  # lowercase only (e.g., "jpg", "png", "webp")
    category: str = "general"  # Category for file organization (e.g., "post", "notice", "avatar")


class PresignOut(Schema):
    """Presigned URL response."""

    upload_url: str
    object_key: str
    asset_id: int


class MediaAssetOut(Schema):
    """Media asset response."""

    id: int
    url: str
    width: int | None
    height: int | None
