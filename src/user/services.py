from core.services import PushService
from user.models import User
from user.schemas import UserUpdateIn


class UserService:
    """Service layer for user operations."""

    @staticmethod
    def get_user(user_id: int) -> User:
        return User.objects.get(id=user_id)

    @staticmethod
    def update_user(user: User, payload: UserUpdateIn) -> User:
        update_data = payload.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        user.save()
        return user

    @staticmethod
    def register_device(user: User, token: str, device_type: str):
        return PushService.register_token(user, token, device_type)

    @staticmethod
    def unregister_device(token: str):
        PushService.unregister_token(token)
