
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.middleware.auth import get_current_user
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.social_account.controller.facebook_page_controller import FacebookPageController


router = APIRouter(prefix="/facebook-pages", tags=["Facebook Pages"])


def get_facebook_page_controller(db: AsyncSession = Depends(get_async_db)) -> FacebookPageController:
    """Dependency to get Facebook page controller"""
    facebook_page_repository = FacebookPageRepository(db)
    social_account_repository = SocialAccountRepository(db)
    facebook_page_service = FacebookPageService(facebook_page_repository, social_account_repository)
    return FacebookPageController(facebook_page_service)


@router.get("/", response_model=dict)
async def get_user_facebook_pages(
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: FacebookPageController = Depends(get_facebook_page_controller)
):
    """Get all Facebook pages for the current user"""
    return await controller.get_user_facebook_pages(db, request)


@router.get("/social-account/{social_account_id}", response_model=dict)
async def get_pages_by_social_account(
    social_account_id: int,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: FacebookPageController = Depends(get_facebook_page_controller)
):
    """Get Facebook pages for a specific social account"""
    return await controller.get_pages_by_social_account(db, request, social_account_id)


@router.post("/sync/{social_account_id}", response_model=dict)
async def sync_facebook_pages(
    social_account_id: int,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: FacebookPageController = Depends(get_facebook_page_controller)
):
    """Manually sync Facebook pages for a social account"""
    return await controller.sync_facebook_pages(db, request, social_account_id)
