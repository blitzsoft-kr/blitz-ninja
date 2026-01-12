import re
import uuid
from datetime import datetime

from ninja import Router
from ninja.errors import HttpError
from ninja.security import django_auth
from ninja_jwt.authentication import JWTAuth

from core.models import MediaAsset
from core.schemas import PresignOut, PresignRequestIn
from core.storage import S3Client
from core.tasks import process_image_conversion

router = Router(tags=["media"])

# Support both JWT (API clients) and Django session (admin panel)
auth_required = [JWTAuth(), django_auth]

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}

EXTENSION_CONTENT_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "webp": "image/webp",
}


@router.post("/presign/", response=PresignOut, auth=auth_required)
def get_presigned_url(request, payload: PresignRequestIn):
    """
    Get presigned URL for direct S3 upload.

    This endpoint is used by:
    - Post image uploads
    - Notice thumbnail uploads
    - Rich editor image uploads
    - Any other image upload needs
    """
    ext = payload.extension.lower()
    category = payload.category.lower()

    # Validate extension
    if not re.match(r"^[a-z0-9]+$", ext):
        raise HttpError(400, "Invalid extension format")

    if ext not in ALLOWED_EXTENSIONS:
        raise HttpError(400, f"Extension not allowed. Use: {', '.join(ALLOWED_EXTENSIONS)}")

    # Validate category
    if not re.match(r"^[a-z0-9_-]+$", category):
        raise HttpError(400, "Invalid category format")

    # Generate object key: {category}/{year}/{month}/{uuid}.{ext}
    now = datetime.now()
    object_key = f"{category}/{now.year}/{now.month:02d}/{uuid.uuid4()}.{ext}"

    content_type = EXTENSION_CONTENT_TYPES.get(ext, "application/octet-stream")

    # Create MediaAsset record
    asset = MediaAsset.objects.create(
        uploader=request.user,
        original_key=object_key,
        original_content_type=content_type,
        conversion_status="pending",
    )

    # Generate presigned URL
    upload_url = S3Client.generate_presigned_put_url(
        object_key=object_key,
        content_type=content_type,
    )

    return {
        "upload_url": upload_url,
        "object_key": object_key,
        "asset_id": asset.id,
    }


@router.post("/upload-complete/{asset_id}/", auth=auth_required)
def confirm_upload(request, asset_id: int):
    """
    Confirm upload completion and trigger image conversion.
    Called by frontend after successful S3 upload.
    """
    try:
        asset = MediaAsset.objects.get(id=asset_id, uploader=request.user)
    except MediaAsset.DoesNotExist as exc:
        raise HttpError(404, "Asset not found") from exc

    # Only convert "post" category images (not notice thumbnails, etc.)
    if asset.conversion_status == "pending" and asset.original_key.startswith("post/"):
        process_image_conversion.delay(asset.id)

    return {"id": asset.id, "url": asset.url}
