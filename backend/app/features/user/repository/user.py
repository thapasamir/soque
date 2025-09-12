from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func

from app.features.user.models.user import User
from app.features.user.dto.request import (
    UserCreateRequest, UserUpdateRequest, UserSearchRequest
)
from app.shared.exceptions import ServiceException


class UserRepository:
    """
    Repository for User database operations.
    
    Note: This repository does NOT handle transactions (commit/rollback).
    Transaction management should be handled at the service layer.
    All methods accept a database session as a parameter for consistency.
    """

    async def find_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Find user by email"""
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def find_by_id(self, db: AsyncSession, user_id: int) -> Optional[User]:
        """Find user by ID"""
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def find_by_username(self, db: AsyncSession, username: str) -> Optional[User]:
        """Find user by username"""
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, user_data: dict) -> User:
        """
        Create new user (pure data operation).
        
        Args:
            db: Database session
            user_data: Dictionary with user fields (including hashed_password)
            
        Returns:
            Created user object
        """
        db_user = User(**user_data)
        db.add(db_user)
        await db.flush()
        await db.refresh(db_user)
        return db_user

    async def update(self, db: AsyncSession, user: User, update_data: dict) -> User:
        """
        Update user information (pure data operation).
        
        Args:
            db: Database session
            user: User object to update
            update_data: Dictionary of fields to update
            
        Returns:
            Updated user object
        """
        for field, value in update_data.items():
            if hasattr(user, field):
                setattr(user, field, value)

        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def update_password(self, db: AsyncSession, user: User, hashed_password: str) -> User:
        """
        Update user password (pure data operation).
        
        Args:
            db: Database session
            user: User object to update
            hashed_password: New hashed password
            
        Returns:
            Updated user object
        """
        user.hashed_password = hashed_password
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def update_last_login(self, db: AsyncSession, user: User) -> User:
        """
        Update user's last login timestamp (pure data operation).
        
        Args:
            db: Database session
            user: User object to update
            
        Returns:
            Updated user object
        """
        from datetime import datetime, timezone
        user.last_login = datetime.now(timezone.utc)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def get_users(self, db: AsyncSession, filters: UserSearchRequest) -> Dict[str, Any]:
        """
        Get users with pagination and filters.
        
        Args:
            db: Database session
            filters: User search/filter request
            
        Returns:
            Dictionary containing users list and pagination info
        """
        query = select(User)
        
        # Apply filters
        conditions = []
        
        if filters.query:
            search_term = f"%{filters.query}%"
            conditions.append(
                or_(
                    User.first_name.ilike(search_term),
                    User.last_name.ilike(search_term),
                    User.email.ilike(search_term),
                    User.username.ilike(search_term)
                )
            )
        
        if filters.is_verified is not None:
            conditions.append(User.is_verified == filters.is_verified)
        
        if filters.is_active is not None:
            conditions.append(User.is_active == filters.is_active)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        offset = (filters.page - 1) * filters.limit
        query = query.offset(offset).limit(filters.limit).order_by(User.created_at.desc())
        
        result = await db.execute(query)
        users = result.scalars().all()
        
        return {
            "users": users,
            "total": total,
            "page": filters.page,
            "limit": filters.limit,
            "pages": (total + filters.limit - 1) // filters.limit
        }

    async def deactivate_user(self, db: AsyncSession, user: User) -> User:
        """
        Deactivate user account (pure data operation).
        
        Args:
            db: Database session
            user: User object to deactivate
            
        Returns:
            Deactivated user object
        """
        user.is_active = False
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def activate_user(self, db: AsyncSession, user: User) -> User:
        """
        Activate user account (pure data operation).
        
        Args:
            db: Database session
            user: User object to activate
            
        Returns:
            Activated user object
        """
        user.is_active = True
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user
