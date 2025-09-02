from fastapi import APIRouter

from app.features.user.routes.user import router as user_router
from app.features.organization.routes.organization import router as organization_router
from app.features.social_account.routes.social_account import router as social_account_router
from app.features.social_account.routes.facebook_pages import router as facebook_pages_router
from app.features.posts.routes.posts import router as posts_router
from app.features.posts.routes.media import router as media_router
from app.features.calendar.routes.calendar import router as calendar_router
from app.api.v1.sse import router as sse_router

api_router = APIRouter()
api_router.include_router(user_router, prefix="/users", tags=["users"])
api_router.include_router(organization_router, prefix="/organizations", tags=["organizations"])
api_router.include_router(social_account_router, prefix="/social-accounts", tags=["social-accounts"])
api_router.include_router(facebook_pages_router)
api_router.include_router(posts_router)
api_router.include_router(media_router)
api_router.include_router(calendar_router)
api_router.include_router(sse_router)
