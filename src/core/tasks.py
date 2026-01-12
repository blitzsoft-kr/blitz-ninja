import tempfile
from datetime import timedelta

from celery import shared_task
from django.utils import timezone


@shared_task
def cleanup_stale_media_assets():
    """
    Delete MediaAsset records that were never uploaded (stale pending status).
    Runs hourly, cleans assets older than 2 hours.
    """
    from core.models import MediaAsset
    from core.storage import S3Client

    cutoff = timezone.now() - timedelta(hours=2)
    stale_assets = MediaAsset.objects.filter(
        conversion_status="pending",
        created_at__lt=cutoff,
    )

    deleted_count = 0
    for asset in stale_assets:
        # Try to delete S3 object (may not exist if never uploaded)
        try:
            S3Client.delete_object(asset.original_key)
        except Exception:
            pass
        asset.delete()
        deleted_count += 1

    return {"deleted": deleted_count}


@shared_task(bind=True, max_retries=3)
def process_image_conversion(self, asset_id: int):
    """Download original image, convert with pyvips, upload converted version."""
    import os

    import pyvips

    from core.models import MediaAsset
    from core.storage import S3Client

    try:
        asset = MediaAsset.objects.get(id=asset_id)
        asset.conversion_status = "processing"
        asset.save(update_fields=["conversion_status"])

        with tempfile.NamedTemporaryFile(suffix=".tmp", delete=False) as tmp_in:
            S3Client.download_file(asset.original_key, tmp_in.name)

            # Get original file size
            original_file_size = os.path.getsize(tmp_in.name)

            image = pyvips.Image.new_from_file(tmp_in.name)

            converted_key = asset.original_key.rsplit(".", 1)[0] + ".webp"

            with tempfile.NamedTemporaryFile(suffix=".webp", delete=False) as tmp_out:
                image.webpsave(tmp_out.name, Q=85)

                # Get converted file size
                converted_file_size = os.path.getsize(tmp_out.name)

                S3Client.upload_file(tmp_out.name, converted_key, "image/webp")

        asset.converted_key = converted_key
        asset.converted_content_type = "image/webp"
        asset.original_file_size = original_file_size
        asset.converted_file_size = converted_file_size
        asset.conversion_status = "completed"
        asset.save(update_fields=[
            "converted_key",
            "converted_content_type",
            "original_file_size",
            "converted_file_size",
            "conversion_status",
        ])

    except MediaAsset.DoesNotExist:
        pass
    except Exception as exc:
        try:
            asset.conversion_status = "failed"
            asset.save(update_fields=["conversion_status"])
        except Exception:
            pass
        raise self.retry(exc=exc, countdown=60) from exc


@shared_task(bind=True, max_retries=3)
def send_push_notification_task(
    self,
    token: str,
    title: str,
    body: str,
    data: dict | None = None,
    image: str | None = None,
):
    """Send push to single device token."""
    from core.fcm import FCMClient, FCMError, FCMTokenInvalidError
    from core.models import DeviceToken

    try:
        FCMClient.send(token, title, body, data, image)
    except FCMTokenInvalidError:
        DeviceToken.objects.filter(token=token).update(is_active=False)
    except FCMError as exc:
        raise self.retry(exc=exc, countdown=60) from exc


@shared_task(bind=True, max_retries=3)
def send_push_to_user_task(
    self,
    user_id: int,
    title: str,
    body: str,
    data: dict | None = None,
    image: str | None = None,
):
    """Send push to all active devices for a user."""
    from core.fcm import FCMClient
    from core.models import DeviceToken

    tokens = list(
        DeviceToken.objects.filter(user_id=user_id, is_active=True).values_list("token", flat=True)
    )

    if not tokens:
        return {"status": "no_tokens"}

    result = FCMClient.send_multicast(tokens, title, body, data, image)

    if result["invalid_tokens"]:
        DeviceToken.objects.filter(token__in=result["invalid_tokens"]).update(is_active=False)

    return result
