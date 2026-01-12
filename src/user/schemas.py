from datetime import datetime

from ninja import Schema


class UserOut(Schema):
    id: int
    email: str
    nickname: str
    created_at: datetime


class UserUpdateIn(Schema):
    nickname: str | None = None


class DeviceTokenIn(Schema):
    token: str
    device_type: str  # ios, android, web


class DeviceTokenOut(Schema):
    id: int
    device_type: str
    is_active: bool
    created_at: datetime
