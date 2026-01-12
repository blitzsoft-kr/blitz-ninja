import httpx
from django.conf import settings
from google.auth.transport.requests import Request
from google.oauth2 import service_account


class FCMError(Exception):
    """Base FCM exception."""

    pass


class FCMTokenInvalidError(FCMError):
    """Token is invalid or unregistered."""

    def __init__(self, token: str, response: dict):
        self.token = token
        self.response = response
        super().__init__(f"Invalid FCM token: {token}")


class FCMClient:
    """
    FCM HTTP v1 API client without firebase_admin.
    Uses google-auth for service account authentication.
    """

    FCM_URL = "https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
    SCOPES = ["https://www.googleapis.com/auth/firebase.messaging"]

    _credentials = None

    @classmethod
    def _get_credentials(cls):
        """Load and cache service account credentials."""
        if cls._credentials is None:
            cls._credentials = service_account.Credentials.from_service_account_file(
                settings.FCM_SERVICE_ACCOUNT_FILE,
                scopes=cls.SCOPES,
            )
        if cls._credentials.expired:
            cls._credentials.refresh(Request())
        return cls._credentials

    @classmethod
    def _get_access_token(cls) -> str:
        """Get valid access token."""
        credentials = cls._get_credentials()
        if not credentials.valid:
            credentials.refresh(Request())
        return credentials.token

    @classmethod
    def send(
        cls,
        token: str,
        title: str,
        body: str,
        data: dict | None = None,
        image: str | None = None,
    ) -> dict:
        """
        Send push notification to a single device.

        Args:
            token: FCM device token
            title: Notification title
            body: Notification body
            data: Optional data payload (key-value strings)
            image: Optional image URL

        Returns:
            FCM API response dict

        Raises:
            FCMError: If send fails
            FCMTokenInvalidError: If token is invalid/unregistered
        """
        url = cls.FCM_URL.format(project_id=settings.FCM_PROJECT_ID)

        message = {
            "token": token,
            "notification": {
                "title": title,
                "body": body,
            },
        }

        if image:
            message["notification"]["image"] = image

        if data:
            message["data"] = {k: str(v) for k, v in data.items()}

        payload = {"message": message}

        with httpx.Client() as client:
            response = client.post(
                url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {cls._get_access_token()}",
                    "Content-Type": "application/json",
                },
                timeout=10.0,
            )

        if response.status_code == 200:
            return response.json()

        error_data = response.json()
        error_code = error_data.get("error", {}).get("code")

        if error_code == 404 or "UNREGISTERED" in str(error_data):
            raise FCMTokenInvalidError(token, error_data)

        raise FCMError(f"FCM send failed: {error_data}")

    @classmethod
    def send_multicast(
        cls,
        tokens: list[str],
        title: str,
        body: str,
        data: dict | None = None,
        image: str | None = None,
    ) -> dict:
        """
        Send push notification to multiple devices.
        Returns success/failure counts and invalid tokens.
        """
        results = {"success": 0, "failure": 0, "invalid_tokens": []}

        for token in tokens:
            try:
                cls.send(token, title, body, data, image)
                results["success"] += 1
            except FCMTokenInvalidError as e:
                results["failure"] += 1
                results["invalid_tokens"].append(e.token)
            except FCMError:
                results["failure"] += 1

        return results
