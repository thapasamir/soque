from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.features.social_account.models.facebook_page import FacebookPage


class FacebookPageRepository:
    """Repository for Facebook page database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_page(self, db: AsyncSession, page_data: Dict[str, Any]) -> FacebookPage:
        """Create a new Facebook page record (pure data operation)"""
        page = FacebookPage(**page_data)
        db.add(page)
        await db.flush()
        await db.refresh(page)
        return page
    
    async def get_page_by_id(self, db: AsyncSession, page_id: str) -> Optional[FacebookPage]:
        """Get Facebook page by Facebook page ID"""
        query = select(FacebookPage).where(FacebookPage.page_id == page_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_pages_by_social_account(self, db: AsyncSession, social_account_id: int) -> List[FacebookPage]:
        """Get all Facebook pages for a social account"""
        query = select(FacebookPage).where(
            FacebookPage.social_account_id == social_account_id
        ).order_by(FacebookPage.name)
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_pages(self, db: AsyncSession, user_id: int) -> List[FacebookPage]:
        """Get all Facebook pages for a user (through social accounts)"""
        from app.features.social_account.models.social_account import SocialAccount
        
        query = select(FacebookPage).join(
            SocialAccount, FacebookPage.social_account_id == SocialAccount.id
        ).where(SocialAccount.user_id == user_id).order_by(FacebookPage.name)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def update_page(self, db: AsyncSession, page: FacebookPage, update_data: Dict[str, Any]) -> FacebookPage:
        """Update Facebook page (pure data operation)"""
        for key, value in update_data.items():
            setattr(page, key, value)
        
        await db.flush()
        await db.refresh(page)
        return page
    
    async def delete_page(self, db: AsyncSession, page: FacebookPage) -> None:
        """Delete Facebook page (pure data operation)"""
        await db.delete(page)
        await db.flush()
    
    async def sync_pages_for_account(
        self, 
        db: AsyncSession,
        social_account_id: int, 
        pages_data: List[Dict[str, Any]]
    ) -> List[FacebookPage]:
        """Sync Facebook pages for a social account (pure data operation)"""
        # Get existing pages for this social account
        existing_pages = await self.get_pages_by_social_account(db, social_account_id)
        existing_page_ids = {page.page_id for page in existing_pages}
        
        synced_pages = []
        incoming_page_ids = set()
        
        # Create or update pages from API data
        for page_data in pages_data:
            page_id = page_data["id"]
            incoming_page_ids.add(page_id)
            
            # Check if page exists globally (not just for this social_account_id)
            # to handle cases where page exists under different social account
            existing_page = await self.get_page_by_id(db, page_id)
            
            if existing_page:
                # Update existing page (and reassign to current social_account_id if needed)
                update_data = {
                    "social_account_id": social_account_id,  # Reassign to current account
                    "name": page_data.get("name"),
                    "username": page_data.get("username"),
                    "category": page_data.get("category"),
                    "about": page_data.get("about"),
                    "website": page_data.get("website"),
                    "phone": page_data.get("phone"),
                    "fan_count": page_data.get("fan_count"),
                    "talking_about_count": page_data.get("talking_about_count"),
                    "picture_url": page_data.get("picture", {}).get("data", {}).get("url"),
                    "cover_url": page_data.get("cover", {}).get("source"),
                    "is_verified": page_data.get("verification_status") == "blue_verified",
                    "is_active": True,  # Reactivate if it was inactive
                    "page_access_token": page_data.get("access_token"),
                    "page_metadata": page_data
                }
                
                for key, value in update_data.items():
                    if value is not None:
                        setattr(existing_page, key, value)
                
                synced_pages.append(existing_page)
            else:
                # Create new page
                new_page_data = {
                    "social_account_id": social_account_id,
                    "page_id": page_id,
                    "name": page_data.get("name"),
                    "username": page_data.get("username"),
                    "category": page_data.get("category"),
                    "about": page_data.get("about"),
                    "website": page_data.get("website"),
                    "phone": page_data.get("phone"),
                    "fan_count": page_data.get("fan_count"),
                    "talking_about_count": page_data.get("talking_about_count"),
                    "picture_url": page_data.get("picture", {}).get("data", {}).get("url"),
                    "cover_url": page_data.get("cover", {}).get("source"),
                    "is_verified": page_data.get("verification_status") == "blue_verified",
                    "page_access_token": page_data.get("access_token"),
                    "page_metadata": page_data
                }
                
                new_page = FacebookPage(**new_page_data)
                db.add(new_page)
                synced_pages.append(new_page)
        
        # Mark pages as inactive if they're no longer accessible
        for existing_page in existing_pages:
            if existing_page.page_id not in incoming_page_ids:
                existing_page.is_active = False
        
        await db.flush()
        
        # Refresh all pages
        for page in synced_pages:
            await db.refresh(page)
        
        return synced_pages
