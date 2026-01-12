from core.models import DeviceToken
from core.tasks import send_push_notification_task, send_push_to_user_task


class PushService:
    """Service layer for push notifications."""

    @staticmethod
    def register_token(user, token: str, device_type: str) -> DeviceToken:
        """Register or update device token for user."""
        device, _ = DeviceToken.objects.update_or_create(
            token=token,
            defaults={
                "user": user,
                "device_type": device_type,
                "is_active": True,
            },
        )
        return device

    @staticmethod
    def unregister_token(token: str):
        """Deactivate a device token."""
        DeviceToken.objects.filter(token=token).update(is_active=False)

    @staticmethod
    def send_to_user(
        user_id: int,
        title: str,
        body: str,
        data: dict | None = None,
        image: str | None = None,
    ):
        """Queue push notification to all user's devices."""
        send_push_to_user_task.delay(user_id, title, body, data, image)

    @staticmethod
    def send_to_token(
        token: str,
        title: str,
        body: str,
        data: dict | None = None,
        image: str | None = None,
    ):
        """Queue push notification to specific device."""
        send_push_notification_task.delay(token, title, body, data, image)
