import logging
from typing import List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.social_account.repository.social_account import SocialAccountRepository

logger = logging.getLogger(__name__)
from app.features.social_account.services.facebook_service import FacebookService
from app.features.social_account.services.instagram_service import InstagramService
from app.features.social_account.services.twitter_service import TwitterService
from app.features.social_account.services.oauth_service import OAuthService
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.social_account.models.social_account import SocialAccount, SocialPlatform
from app.features.social_account.dto.request import (
    SocialAccountUpdateRequest, OAuthInitiateRequest, OAuthCallbackRequest
)
from app.features.social_account.dto.response import (
    SocialAccountResponse, SocialPlatformStatsResponse, SocialAccountSummaryResponse, 
    OAuthInitiateResponse, OAuthCallbackResponse
)
from app.shared.exceptions import ServiceException
from app.core.transaction import transaction


class SocialAccountService:
    def __init__(self, social_account_repository: SocialAccountRepository, facebook_page_repository: FacebookPageRepository):
        self.social_account_repository = social_account_repository
        self.facebook_service = FacebookService()
        self.instagram_service = InstagramService()
        self.twitter_service = TwitterService()
        self.oauth_service = OAuthService()
        self.facebook_page_service = FacebookPageService(facebook_page_repository)

    def _to_social_account_response(self, account: SocialAccount) -> SocialAccountResponse:
        """Convert SocialAccount model to response DTO"""
        return SocialAccountResponse(
            id=account.id,
            platform=account.platform,
            platform_user_id=account.platform_user_id,
            username=account.username,
            display_name=account.display_name,
            status=account.status,
            is_active=account.is_active,
            account_metadata=account.account_metadata,
            created_at=account.created_at,
            updated_at=account.updated_at
        )


    async def get_user_accounts(self, db: AsyncSession, user_id: int) -> List[SocialAccountResponse]:
        """Get all social accounts for a user"""
        accounts = await self.social_account_repository.find_by_user_id(db, user_id)
        return [self._to_social_account_response(account) for account in accounts]

    async def get_account_by_id(self, db: AsyncSession, account_id: int, user_id: int) -> SocialAccountResponse:
        """Get social account by ID (with user verification)"""
        account = await self.social_account_repository.find_by_id(db, account_id)
        
        if not account:
            raise ServiceException("Social account not found", 404)
        
        if account.user_id != user_id:
            raise ServiceException("Access denied", 403)
        
        return self._to_social_account_response(account)

    async def update_account(
        self, 
        db: AsyncSession,
        account_id: int, 
        user_id: int, 
        update_data: SocialAccountUpdateRequest
    ) -> SocialAccountResponse:
        """Update social account"""
        async with transaction(db):
            # Verify account exists and belongs to user
            account = await self.social_account_repository.find_by_id(db, account_id)
            if not account or account.user_id != user_id:
                raise ServiceException("Social account not found", 404)
            
            # Prepare update data
            update_dict = {}
            if update_data.is_active is not None:
                update_dict['is_active'] = update_data.is_active
            if update_data.status is not None:
                update_dict['status'] = update_data.status
            
            updated_account = await self.social_account_repository.update(db, account, update_dict)
            return self._to_social_account_response(updated_account)

    async def disconnect_account(self, db: AsyncSession, account_id: int, user_id: int) -> bool:
        """Disconnect social account"""
        async with transaction(db):
            # Verify account exists and belongs to user
            account = await self.social_account_repository.find_by_id(db, account_id)
            if not account or account.user_id != user_id:
                raise ServiceException("Social account not found", 404)
            
            await self.social_account_repository.delete(db, account)
            return True


    async def get_user_summary(self, db: AsyncSession, user_id: int) -> SocialAccountSummaryResponse:
        """Get user's social accounts summary"""
        # Get all accounts
        accounts = await self.social_account_repository.find_by_user_id(db, user_id)
        
        # Get platform stats
        platform_stats = await self.social_account_repository.get_platform_stats(db, user_id)
        
        # Get recent connections (last 5)
        recent_accounts = accounts[:5]
        
        return SocialAccountSummaryResponse(
            total_accounts=len(accounts),
            platforms=[
                SocialPlatformStatsResponse(**stats) for stats in platform_stats
            ],
            recent_connections=[
                self._to_social_account_response(account) for account in recent_accounts
            ]
        )

    # Additional methods for token refresh and platform-specific operations
    async def refresh_account_token(self, db: AsyncSession, account_id: int, user_id: int) -> SocialAccountResponse:
        """Refresh access token for a social account"""
        async with transaction(db):
            account = await self.social_account_repository.find_by_id(db, account_id)
            
            if not account or account.user_id != user_id:
                raise ServiceException("Social account not found", 404)
            
            try:
                if account.platform == SocialPlatform.FACEBOOK:
                    # Facebook uses access token exchange, not refresh token
                    token_data = await self.facebook_service.refresh_token(account.access_token)
                elif account.platform == SocialPlatform.INSTAGRAM:
                    # Instagram uses traditional refresh token flow
                    if not account.refresh_token:
                        raise ServiceException("No refresh token available for Instagram account", 400)
                    token_data = await self.instagram_service.refresh_token(account.refresh_token)
                else:
                    raise ServiceException("Token refresh not supported for this platform", 400)
                
                # Update account with new token
                update_data = {
                    'access_token': token_data.get('access_token'),
                    'token_expires_at': datetime.utcnow() + timedelta(seconds=token_data.get('expires_in', 3600))
                }
                
                updated_account = await self.social_account_repository.update(db, account, update_data)
                return self._to_social_account_response(updated_account)
            except Exception as e:
                raise ServiceException(f"Failed to refresh token: {str(e)}", 500)

    # OAuth flow methods
    async def initiate_oauth_flow(self, request: OAuthInitiateRequest, user_id: int) -> OAuthInitiateResponse:
        """Initiate OAuth flow for a platform"""
        return self.oauth_service.initiate_oauth_flow(request, user_id)

    async def handle_oauth_callback(self, db: AsyncSession, callback_request: OAuthCallbackRequest) -> OAuthCallbackResponse:
        """Handle OAuth callback and create or update social account"""
        async with transaction(db):
            # Handle OAuth callback and get token data
            token_data, user_id = await self.oauth_service.handle_oauth_callback(callback_request)
            
            # Business logic: Check if account already exists
            existing_account = await self.social_account_repository.find_by_user_and_platform(
                db, int(user_id), callback_request.platform
            )
            
            # Get platform-specific user info and prepare account data
            if callback_request.platform == SocialPlatform.FACEBOOK:
                user_info = await self.facebook_service.verify_access_token(token_data['access_token'])
                account_data = self.facebook_service.prepare_account_data(
                    int(user_id), 
                    token_data, 
                    user_info,
                    token_data.get('scope')
                )
            elif callback_request.platform == SocialPlatform.INSTAGRAM:
                # Verify access token and validate account type (Business/Creator only)
                user_info = await self.instagram_service.verify_access_token(token_data['access_token'])
                
                # Verify Facebook Page linking (Instagram Business accounts require this)
                page_linking_info = await self.instagram_service.verify_facebook_page_linking(
                    token_data['access_token'],
                    user_info['id']
                )
                
                # Log warning if page linking cannot be verified
                if not page_linking_info.get('linked'):
                    logger.warning(
                        f"Instagram account {user_info.get('username')} may not be linked to Facebook Page: "
                        f"{page_linking_info.get('warning', 'Unknown issue')}"
                    )
                
                # Try to get insights for business accounts
                insights = None
                try:
                    insights = await self.instagram_service.get_user_insights(
                        token_data['access_token'], 
                        user_info['id']
                    )
                except ServiceException:
                    pass
                
                account_data = self.instagram_service.prepare_account_data(
                    int(user_id), 
                    token_data, 
                    user_info,
                    token_data.get('scope'),
                    insights
                )
            elif callback_request.platform == SocialPlatform.TWITTER:
                # Verify Twitter access token and get user info
                user_info = await self.twitter_service.verify_access_token(token_data['access_token'])
                account_data = self.twitter_service.prepare_account_data(
                    int(user_id),
                    token_data,
                    user_info,
                    token_data.get('scope')
                )
            else:
                raise ServiceException(f"OAuth not supported for {callback_request.platform.value}", 400)

            # Create or update account in database
            if existing_account:
                # Update existing account with fresh tokens and info
                account = await self.social_account_repository.update(db, existing_account, account_data)
                message = f"{callback_request.platform.value.title()} account reconnected successfully"
            else:
                # Create new account
                account = await self.social_account_repository.create(db, account_data)
                message = f"{callback_request.platform.value.title()} account connected successfully"
            
            # For Facebook accounts, automatically sync pages
            if callback_request.platform == SocialPlatform.FACEBOOK:
                try:
                    await self.facebook_page_service.sync_facebook_pages(
                        db,
                        account.id, 
                        token_data['access_token']
                    )
                except Exception as e:
                    # Don't fail the OAuth if page sync fails
                    logger.warning(f"Failed to sync Facebook pages: {str(e)}")
            
            return OAuthCallbackResponse(
                success=True,
                account=self._to_social_account_response(account),
                message=message
            )
