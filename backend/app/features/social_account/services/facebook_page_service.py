from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.models.facebook_page import FacebookPage
from app.features.social_account.services.facebook_service import FacebookService
from app.shared.exceptions import ServiceException
from app.core.transaction import transaction


class FacebookPageService:
    """Service for managing Facebook pages"""
    
    def __init__(self, facebook_page_repository: FacebookPageRepository, social_account_repository: SocialAccountRepository = None):
        self.facebook_page_repository = facebook_page_repository
        self.social_account_repository = social_account_repository
        self.facebook_service = FacebookService()
    
    async def get_user_facebook_pages(self, db: AsyncSession, user_id: int) -> List[FacebookPage]:
        """Get all Facebook pages for a user"""
        return await self.facebook_page_repository.get_user_pages(db, user_id)
    
    async def get_pages_by_social_account(self, db: AsyncSession, social_account_id: int) -> List[FacebookPage]:
        """Get Facebook pages for a social account"""
        return await self.facebook_page_repository.get_pages_by_social_account(db, social_account_id)
    
    async def sync_facebook_pages(self, db: AsyncSession, social_account_id: int, user_access_token: str) -> List[FacebookPage]:
        """Sync Facebook pages from Facebook API"""
        async with transaction(db):
            # Get pages from Facebook API
            pages_response = await self.facebook_service.get_user_pages(user_access_token)
            pages_data = pages_response.get('data', [])
            
            # Sync with database
            synced_pages = await self.facebook_page_repository.sync_pages_for_account(
                db, social_account_id, pages_data
            )
            
            return synced_pages
    
    async def get_page_by_id(self, db: AsyncSession, page_id: str, user_id: int) -> FacebookPage:
        """Get Facebook page by ID with user verification"""
        page = await self.facebook_page_repository.get_page_by_id(db, page_id)
        if not page:
            raise ServiceException("Facebook page not found", 404)
        
        # Verify user has access to this page through social account
        user_pages = await self.get_user_facebook_pages(db, user_id)
        user_page_ids = {p.page_id for p in user_pages}
        
        if page_id not in user_page_ids:
            raise ServiceException("Access denied to Facebook page", 403)
        
        return page
    
    async def validate_user_page_access(self, db: AsyncSession, user_id: int, page_ids: List[str]) -> List[FacebookPage]:
        """Validate that user has access to all specified Facebook pages"""
        user_pages = await self.get_user_facebook_pages(db, user_id)
        user_page_dict = {p.page_id: p for p in user_pages}
        
        validated_pages = []
        for page_id in page_ids:
            if page_id not in user_page_dict:
                raise ServiceException(f"Access denied to Facebook page: {page_id}", 403)
            
            page = user_page_dict[page_id]
            if not page.is_active:
                raise ServiceException(f"Facebook page is not active: {page_id}", 400)
            
            validated_pages.append(page)
        
        return validated_pages
    
    async def sync_facebook_pages_for_user(self, db: AsyncSession, social_account_id: int, user_id: int) -> List[FacebookPage]:
        """Sync Facebook pages for a social account with user validation"""
        if not self.social_account_repository:
            raise ServiceException("Social account repository not available", 500)
        
        # Validate that user owns this social account
        social_account = await self.social_account_repository.find_by_id(db, social_account_id)
        
        if not social_account or social_account.user_id != user_id:
            raise ServiceException("Access denied to social account", 403)
        
        # Sync pages using the social account's access token
        synced_pages = await self.sync_facebook_pages(
            db,
            social_account_id, 
            social_account.access_token
        )
        
        return synced_pages
