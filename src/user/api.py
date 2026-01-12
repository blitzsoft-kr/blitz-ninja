from ninja import Router
from ninja_jwt.authentication import JWTAuth

from user.schemas import DeviceTokenIn, DeviceTokenOut, UserOut, UserUpdateIn
from user.services import UserService

router = Router(tags=["user"])


@router.get("/me/", response=UserOut, auth=JWTAuth())
def get_me(request):
    """Get current user profile."""
    user = request.user
    return {
        "id": user.id,
        "email": user.email,
        "nickname": user.nickname,
        "created_at": user.created_at,
    }


@router.patch("/me/", response=UserOut, auth=JWTAuth())
def update_me(request, payload: UserUpdateIn):
    """Update current user profile."""
    user = UserService.update_user(request.user, payload)
    return {
        "id": user.id,
        "email": user.email,
        "nickname": user.nickname,
        "created_at": user.created_at,
    }


@router.post("/device/", response=DeviceTokenOut, auth=JWTAuth())
def register_device(request, payload: DeviceTokenIn):
    """Register device for push notifications."""
    device = UserService.register_device(request.user, payload.token, payload.device_type)
    return {
        "id": device.id,
        "device_type": device.device_type,
        "is_active": device.is_active,
        "created_at": device.created_at,
    }


@router.delete("/device/", auth=JWTAuth())
def unregister_device(request, token: str):
    """Unregister device from push notifications."""
    UserService.unregister_device(token)
    return {"success": True}
