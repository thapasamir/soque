from typing import Dict, Any
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.social_account.services.social_account import SocialAccountService
from app.features.social_account.dto.request import (
    SocialAccountUpdateRequest, OAuthInitiateRequest, OAuthCallbackRequest
)
from app.shared.response import ServerResponse
from app.middleware.auth import get_request_user


class SocialAccountController:
    def __init__(self, social_account_service: SocialAccountService):
        self.social_account_service = social_account_service

    # Account management endpoints
    async def get_user_accounts(self, db: AsyncSession, request: Request) -> Dict[str, Any]:
        """Get all social accounts for the current user"""
        current_user = get_request_user(request)
        result = await self.social_account_service.get_user_accounts(db, current_user.id)
        return ServerResponse.success(result, "Social accounts retrieved successfully").to_dict()

    async def get_account_by_id(self, db: AsyncSession, request: Request, account_id: int) -> Dict[str, Any]:
        """Get social account by ID"""
        current_user = get_request_user(request)
        result = await self.social_account_service.get_account_by_id(db, account_id, current_user.id)
        return ServerResponse.success(result, "Social account retrieved successfully").to_dict()

    async def update_account(
        self, 
        db: AsyncSession,
        request: Request, 
        account_id: int, 
        update_data: SocialAccountUpdateRequest
    ) -> Dict[str, Any]:
        """Update social account"""
        current_user = get_request_user(request)
        result = await self.social_account_service.update_account(
            db,
            account_id, 
            current_user.id, 
            update_data
        )
        return ServerResponse.success(result, "Social account updated successfully").to_dict()

    async def disconnect_account(self, db: AsyncSession, request: Request, account_id: int) -> Dict[str, Any]:
        """Disconnect social account"""
        current_user = get_request_user(request)
        await self.social_account_service.disconnect_account(db, account_id, current_user.id)
        return ServerResponse.success(None, "Social account disconnected successfully").to_dict()

    # List and filter endpoints
    async def get_user_summary(self, db: AsyncSession, request: Request) -> Dict[str, Any]:
        """Get user's social accounts summary"""
        current_user = get_request_user(request)
        result = await self.social_account_service.get_user_summary(db, current_user.id)
        return ServerResponse.success(result, "Social accounts summary retrieved successfully").to_dict()

    async def refresh_account_token(self, db: AsyncSession, request: Request, account_id: int) -> Dict[str, Any]:
        """Refresh access token for social account"""
        current_user = get_request_user(request)
        result = await self.social_account_service.refresh_account_token(db, account_id, current_user.id)
        return ServerResponse.success(result, "Access token refreshed successfully").to_dict()

    # OAuth endpoints
    async def initiate_oauth(self, request: Request, oauth_request: OAuthInitiateRequest) -> Dict[str, Any]:
        """Initiate OAuth flow"""
        current_user = get_request_user(request)
        result = await self.social_account_service.initiate_oauth_flow(oauth_request, current_user.id)
        return ServerResponse.success(result, f"OAuth flow initiated for {oauth_request.platform.value}").to_dict()

    async def oauth_callback(self, db: AsyncSession, callback_request: OAuthCallbackRequest) -> Dict[str, Any]:
        """Handle OAuth callback"""
        result = await self.social_account_service.handle_oauth_callback(db, callback_request)
        return ServerResponse.success(result, result.message).to_dict()
