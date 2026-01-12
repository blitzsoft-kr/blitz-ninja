from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController

from core.api import router as core_router
from notice.api import router as notice_router
from post.api import router as post_router
from user.api import router as user_router

api = NinjaExtraAPI(
    title="Blitzninja API",
    version="1.0.0",
    description="Blitzninja API",
    csrf=False,
)

# JWT auth endpoints
api.register_controllers(NinjaJWTDefaultController)

# App routers
api.add_router("/user/", user_router)
api.add_router("/post/", post_router)
api.add_router("/notice/", notice_router)
api.add_router("/media/", core_router)
