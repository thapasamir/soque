from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.orm import joinedload

from app.features.social_account.models.social_account import SocialAccount, SocialPlatform, SocialAccountStatus
from app.shared.exceptions import ServiceException


class SocialAccountRepository:
    """
    Repository for SocialAccount database operations.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_id(self, db: AsyncSession, account_id: int) -> Optional[SocialAccount]:
        """Find social account by ID"""
        result = await db.execute(
            select(SocialAccount)
            .where(SocialAccount.id == account_id)
            .options(joinedload(SocialAccount.user))
        )
        return result.scalar_one_or_none()

    async def find_by_user_and_platform(
        self, 
        db: AsyncSession, 
        user_id: int, 
        platform: SocialPlatform
    ) -> Optional[SocialAccount]:
        """Find social account by user and platform"""
        result = await db.execute(
            select(SocialAccount)
            .where(and_(
                SocialAccount.user_id == user_id,
                SocialAccount.platform == platform
            ))
        )
        return result.scalar_one_or_none()

    async def find_by_platform_user_id(
        self, 
        db: AsyncSession, 
        platform: SocialPlatform, 
        platform_user_id: str
    ) -> Optional[SocialAccount]:
        """Find social account by platform and platform user ID"""
        result = await db.execute(
            select(SocialAccount)
            .where(and_(
                SocialAccount.platform == platform,
                SocialAccount.platform_user_id == platform_user_id
            ))
        )
        return result.scalar_one_or_none()

    async def find_by_user_id(self, db: AsyncSession, user_id: int) -> List[SocialAccount]:
        """Find all social accounts for a user"""
        result = await db.execute(
            select(SocialAccount)
            .where(SocialAccount.user_id == user_id)
            .order_by(desc(SocialAccount.created_at))
        )
        return result.scalars().all()

    async def create(self, db: AsyncSession, account_data: Dict[str, Any]) -> SocialAccount:
        """
        Create new social account (pure data operation).
        
        Args:
            db: Database session
            account_data: Social account data dictionary
            
        Returns:
            Created social account object
        """
        db_account = SocialAccount(**account_data)
        db.add(db_account)
        await db.flush()
        await db.refresh(db_account)
        return db_account

    async def update(
        self, 
        db: AsyncSession, 
        account: SocialAccount, 
        update_data: Dict[str, Any]
    ) -> SocialAccount:
        """
        Update social account (pure data operation).
        
        Args:
            db: Database session
            account: SocialAccount object to update
            update_data: Dictionary of fields to update
            
        Returns:
            Updated social account object
        """
        for key, value in update_data.items():
            if hasattr(account, key):
                setattr(account, key, value)

        db.add(account)
        await db.flush()
        await db.refresh(account)
        return account

    async def delete(self, db: AsyncSession, account: SocialAccount) -> None:
        """
        Delete social account (pure data operation).
        
        Args:
            db: Database session
            account: SocialAccount object to delete
        """
        await db.delete(account)
        await db.flush()


    async def get_platform_stats(self, db: AsyncSession, user_id: int) -> List[Dict[str, Any]]:
        """
        Get statistics by platform for a user.
        
        Args:
            db: Database session
            user_id: ID of user
            
        Returns:
            List of platform statistics dictionaries
        """
        # SQLite-compatible approach - get all accounts and calculate stats in Python
        result = await db.execute(
            select(SocialAccount)
            .where(SocialAccount.user_id == user_id)
        )
        
        accounts = result.scalars().all()
        
        # Group by platform and calculate stats
        platform_stats = {}
        for account in accounts:
            platform = account.platform
            if platform not in platform_stats:
                platform_stats[platform] = {
                    'total': 0,
                    'active': 0,
                    'error': 0
                }
            
            platform_stats[platform]['total'] += 1
            if account.is_active:
                platform_stats[platform]['active'] += 1
            if account.status == SocialAccountStatus.ERROR:
                platform_stats[platform]['error'] += 1
        
        # Convert to the expected format
        stats = []
        for platform, counts in platform_stats.items():
            stats.append({
                'platform': platform,
                'total_accounts': counts['total'],
                'active_accounts': counts['active'],
                'inactive_accounts': counts['total'] - counts['active'],
                'error_accounts': counts['error']
            })
        
        return stats
