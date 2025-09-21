from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_async_db
from app.features.social_account.controller.social_account import SocialAccountController
from app.features.social_account.services.social_account import SocialAccountService
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.dto.request import (
    SocialAccountUpdateRequest, OAuthInitiateRequest, OAuthCallbackRequest
)
from app.middleware.auth import get_current_user

router = APIRouter()


def get_social_account_controller(db: AsyncSession = Depends(get_async_db)) -> SocialAccountController:
    """Dependency to get SocialAccountController instance"""
    repository = SocialAccountRepository(db)
    facebook_page_repository = FacebookPageRepository(db)
    service = SocialAccountService(repository, facebook_page_repository)
    return SocialAccountController(service)


# Account management endpoints
@router.get("/", response_model=dict)
async def get_user_social_accounts(
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Get all social accounts for the current user"""
    return await controller.get_user_accounts(db, request)


@router.get("/summary", response_model=dict)
async def get_social_accounts_summary(
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Get user's social accounts summary with statistics"""
    return await controller.get_user_summary(db, request)



@router.get("/{account_id}", response_model=dict)
async def get_social_account_by_id(
    account_id: int,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Get social account by ID"""
    return await controller.get_account_by_id(db, request, account_id)


@router.patch("/{account_id}", response_model=dict)
async def update_social_account(
    account_id: int,
    request: Request,
    update_data: SocialAccountUpdateRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Update social account settings"""
    return await controller.update_account(db, request, account_id, update_data)


@router.delete("/{account_id}", response_model=dict)
async def disconnect_social_account(
    account_id: int,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Disconnect social account"""
    return await controller.disconnect_account(db, request, account_id)


@router.post("/{account_id}/refresh-token", response_model=dict)
async def refresh_social_account_token(
    account_id: int,
    request: Request,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Refresh access token for social account"""
    return await controller.refresh_account_token(db, request, account_id)


# OAuth endpoints
@router.post("/oauth/initiate", response_model=dict)
async def initiate_oauth_flow(
    request: Request,
    oauth_request: OAuthInitiateRequest,
    current_user = Depends(get_current_user),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Initiate OAuth flow for social media platform"""
    return await controller.initiate_oauth(request, oauth_request)


@router.post("/oauth/callback", response_model=dict)
async def handle_oauth_callback(
    request: Request,
    callback_request: OAuthCallbackRequest,
    db: AsyncSession = Depends(get_async_db),
    controller: SocialAccountController = Depends(get_social_account_controller)
):
    """Handle OAuth callback from social media platform"""
    return await controller.oauth_callback(db, callback_request)
