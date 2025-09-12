from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
import logging

from app.features.user.repository.user import UserRepository
from app.features.user.models.user import User
from app.features.user.dto.request import (
    UserCreateRequest, UserUpdateRequest, UserLoginRequest, UserPasswordResetRequest,
    UserPasswordResetConfirmRequest, UserPasswordChangeRequest, UserSearchRequest
)
from app.features.user.dto.response import (
    UserResponse, UserAuthResponse, UserListResponse
)
from app.features.user.schema.user import BlockUserDto
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, verify_token
from app.core.config import settings
from app.core.transaction import transaction
from app.shared.exceptions import ServiceException

logger = logging.getLogger(__name__)


class UserService:
    """
    Service layer for user operations.
    
    This service handles business logic and transaction management.
    All database transactions are managed here (commit/rollback).
    """
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def _to_user_response(self, user: User) -> UserResponse:
        """Convert User model to response DTO (excludes sensitive fields)"""
        return UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
            phone_number=user.phone_number
        )

    # Authentication methods
    async def register(self, db: AsyncSession, user_data: UserCreateRequest) -> UserAuthResponse:
        """
        Register a new user and return tokens.
        Optionally creates or joins an organization.
        
        Args:
            db: Database session
            user_data: User registration data
            
        Returns:
            Auth response with tokens and user info
        """
        from app.features.organization.repository.organization import OrganizationRepository
        from app.features.organization.dto.request import OrganizationCreateRequest
        
        async with transaction(db):
            # Business validation: Check if email already exists
            existing_user = await self.user_repository.find_by_email(db, user_data.email)
            if existing_user:
                raise ServiceException("Email already exists", 409)

            # Business validation: Check if username already taken
            existing_username = await self.user_repository.find_by_username(db, user_data.username)
            if existing_username:
                raise ServiceException("Username already taken", 409)
            
            # Hash password
            hashed_password = get_password_hash(user_data.password)
            
            # Prepare user data
            user_dict = user_data.dict()
            user_dict.pop("password", None)
            user_dict.pop("organization", None)  # Handle separately
            user_dict["hashed_password"] = hashed_password
            
            # Create user
            user = await self.user_repository.create(db, user_dict)
            
            # Handle organization creation/joining if provided
            if user_data.organization:
                org_repo = OrganizationRepository()
                
                if user_data.organization.action == "create":
                    # Create new organization and make user admin
                    org_data = {
                        "name": user_data.organization.organization_name,
                        "email": user_data.organization.organization_email,
                        "description": user_data.organization.organization_description,
                    }
                    logger.info(f"Creating organization with data: {org_data}")
                    org = await org_repo.create(db, org_data)
                    logger.info(f"Organization created with ID: {org.id}, name: {org.name}")
                    
                    # Add user as admin with accepted status
                    logger.info(f"Adding user {user.id} ({user.email}) as admin to organization {org.id}")
                    member = await org_repo.add_member(
                        db, 
                        organization_id=org.id, 
                        user_id=user.id, 
                        role="admin",
                        status="accepted"
                    )
                    logger.info(f"Member added - ID: {member.id}, Role: {member.role}, Status: {member.status}, Active: {member.is_active}")
                    logger.info(f"User {user.email} created organization '{org.name}' and joined as admin")
                    
                elif user_data.organization.action == "join":
                    # Join existing organization as member with pending status (requires admin approval)
                    org = await org_repo.find_by_id(db, user_data.organization.organization_id)
                    if not org:
                        raise ServiceException("Organization not found", 404)
                    
                    if not org.is_active:
                        raise ServiceException("Organization is not active", 400)
                    
                    if org.is_blocked:
                        raise ServiceException("Organization is blocked", 400)
                    
                    # Check if already a member
                    existing_member = await org_repo.find_member(db, org.id, user.id)
                    if existing_member:
                        if existing_member.is_active and existing_member.status == "accepted":
                            raise ServiceException("User is already an active member of this organization", 409)
                        elif existing_member.is_active and existing_member.status == "pending":
                            raise ServiceException("You already have a pending request to join this organization", 409)
                        else:
                            # Reactivate and update existing member record
                            existing_member.is_active = True
                            existing_member.status = "pending"
                            existing_member.role = "member"
                            await org_repo.update_member(db, existing_member)
                    else:
                        # Add user as member with pending status
                        await org_repo.add_member(
                            db,
                            organization_id=org.id,
                            user_id=user.id,
                            role="member",
                            status="pending"
                        )
                    logger.info(f"User {user.email} requested to join organization '{org.name}' (pending approval)")
            
            logger.info(f"User registered successfully: {user.email}")
            
        # Get user's primary organization (first accepted organization)
        org_id = None
        if user_data.organization and user_data.organization.action == "create":
            # Organization was just created, get it from the database
            from app.features.organization.repository.organization import OrganizationRepository
            org_repo = OrganizationRepository()
            user_orgs = await org_repo.get_user_organizations(db, user.id)
            if user_orgs:
                org_id = user_orgs[0].id
                logger.info(f"User {user.email} primary organization ID: {org_id}")
        
        # Generate tokens (same as login)
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        
        access_token = create_access_token(
            subject=user.id, expires_delta=access_token_expires, organization_id=org_id
        )
        refresh_token = create_refresh_token(
            subject=user.id, expires_delta=refresh_token_expires
        )
        
        return UserAuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=self._to_user_response(user)
        )

    async def login(self, db: AsyncSession, login_data: UserLoginRequest) -> UserAuthResponse:
        """
        Authenticate user and return tokens.
        
        Args:
            db: Database session
            login_data: Login credentials
            
        Returns:
            Auth response with tokens and user info
        """
        user = await self.user_repository.find_by_email(db, login_data.email)
        if not user:
            raise ServiceException("Invalid email or password", 401)
        
        if not verify_password(login_data.password, user.hashed_password):
            raise ServiceException("Invalid email or password", 401)
        
        if not user.is_active:
            raise ServiceException("Account is deactivated", 401)
        
        # Update last login in a transaction
        async with transaction(db):
            await self.user_repository.update_last_login(db, user)
        
        # Get user's primary organization (first accepted organization)
        org_id = None
        from app.features.organization.repository.organization import OrganizationRepository
        org_repo = OrganizationRepository()
        user_orgs = await org_repo.get_user_organizations(db, user.id)
        if user_orgs:
            org_id = user_orgs[0].id
            logger.debug(f"User {user.email} primary organization ID: {org_id}")
        
        # Generate tokens
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        
        access_token = create_access_token(
            subject=user.id, expires_delta=access_token_expires, organization_id=org_id
        )
        refresh_token = create_refresh_token(
            subject=user.id, expires_delta=refresh_token_expires
        )
        
        logger.info(f"User logged in successfully: {user.email}")
        return UserAuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=self._to_user_response(user)
        )

    async def forgot_password(self, db: AsyncSession, forgot_data: UserPasswordResetRequest) -> Dict[str, str]:
        """Handle forgot password request"""
        user = await self.user_repository.find_by_email(db, forgot_data.email)
        if not user:
            raise ServiceException("User not found", 404)
        
        # TODO: Generate OTP and send email
        # For now, just return success message
        return {"message": "Password reset instructions sent to your email"}

    async def reset_password(self, db: AsyncSession, user_id: int, reset_data: UserPasswordResetConfirmRequest) -> Dict[str, str]:
        """Reset user password with OTP"""
        async with transaction(db):
            # Business logic: Find user
            user = await self.user_repository.find_by_id(db, user_id)
            if not user:
                raise ServiceException("User not found", 404)
            
            # TODO: Verify OTP
            # For now, just update password
            hashed_password = get_password_hash(reset_data.new_password)
            await self.user_repository.update_password(db, user, hashed_password)
            
            logger.info(f"Password reset successful for user: {user.email}")
            return {"message": "Password reset successful"}

    async def refresh_token(self, db: AsyncSession, refresh_token: str) -> UserAuthResponse:
        """Refresh access token using refresh token"""
        user_id = verify_token(refresh_token)
        if not user_id:
            raise ServiceException("Invalid refresh token", 401)
        
        user = await self.user_repository.find_by_id(db, int(user_id))
        if not user or not user.is_active:
            raise ServiceException("User not found or inactive", 401)
        
        # Generate new tokens
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        
        access_token = create_access_token(
            subject=user.id, expires_delta=access_token_expires
        )
        new_refresh_token = create_refresh_token(
            subject=user.id, expires_delta=refresh_token_expires
        )
        
        return UserAuthResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            user=self._to_user_response(user)
        )

    # User management methods
    async def get_user_by_id(self, db: AsyncSession, user_id: int) -> UserResponse:
        """Get user by ID"""
        user = await self.user_repository.find_by_id(db, user_id)
        if not user:
            raise ServiceException("User not found", 404)
        return self._to_user_response(user)

    async def get_users(self, db: AsyncSession, filters: UserSearchRequest) -> UserListResponse:
        """Get users with pagination and filters"""
        result = await self.user_repository.get_users(db, filters)
        
        # Convert users to response format
        users_data = [self._to_user_response(user) for user in result["users"]]
        
        return UserListResponse(
            users=users_data,
            total=result["total"],
            page=result["page"],
            limit=result["limit"],
            pages=result["pages"]
        )

    async def update_user(self, db: AsyncSession, user_id: int, user_data: UserUpdateRequest, current_user) -> UserResponse:
        """Update user profile"""
        # Business logic: Users can only update their own profile
        if current_user.id != user_id:
            raise ServiceException("You can only update your own profile", 403)
        
        async with transaction(db):
            # Business logic: Find user
            user = await self.user_repository.find_by_id(db, user_id)
            if not user:
                raise ServiceException("User not found", 404)
            
            # Update user
            update_data = user_data.dict(exclude_unset=True)
            updated_user = await self.user_repository.update(db, user, update_data)
            logger.info(f"User profile updated: {updated_user.email}")
            return self._to_user_response(updated_user)

    async def change_password(
        self, db: AsyncSession, user_id: int, password_data: UserPasswordChangeRequest, current_user
    ) -> Dict[str, str]:
        """Change user password"""
        # Business logic: Users can only change their own password
        if current_user.id != user_id:
            raise ServiceException("You can only change your own password", 403)
        
        # Business logic: Find and validate user
        user = await self.user_repository.find_by_id(db, user_id)
        if not user:
            raise ServiceException("User not found", 404)
        
        # Business logic: Verify current password
        if not verify_password(password_data.current_password, user.hashed_password):
            raise ServiceException("Current password is incorrect", 401)
        
        async with transaction(db):
            hashed_new_password = get_password_hash(password_data.new_password)
            await self.user_repository.update_password(db, user, hashed_new_password)
            logger.info(f"Password changed for user: {user.email}")
            return {"message": "Password changed successfully"}


    async def block_user(self, db: AsyncSession, user_id: int, block_data: BlockUserDto) -> Dict[str, str]:
        """Block user"""
        user = await self.user_repository.find_by_id(db, user_id)
        if not user:
            raise ServiceException("User not found", 404)
        
        # TODO: Implement blocking logic
        return {"message": "User blocked successfully"}

    async def unblock_user(self, db: AsyncSession, user_id: int) -> Dict[str, str]:
        """Unblock user"""
        user = await self.user_repository.find_by_id(db, user_id)
        if not user:
            raise ServiceException("User not found", 404)
        
        # TODO: Implement unblocking logic
        return {"message": "User unblocked successfully"}

    async def deactivate_user(self, db: AsyncSession, user_id: int) -> Dict[str, str]:
        """Deactivate user"""
        async with transaction(db):
            # Business logic: Find user
            user = await self.user_repository.find_by_id(db, user_id)
            if not user:
                raise ServiceException("User not found", 404)
            
            # Deactivate user
            updated_user = await self.user_repository.deactivate_user(db, user)
            logger.info(f"User deactivated: {updated_user.email}")
            return {"message": "User deactivated successfully"}

    async def activate_user(self, db: AsyncSession, user_id: int) -> Dict[str, str]:
        """Activate user"""
        async with transaction(db):
            # Business logic: Find user
            user = await self.user_repository.find_by_id(db, user_id)
            if not user:
                raise ServiceException("User not found", 404)
            
            # Activate user
            updated_user = await self.user_repository.activate_user(db, user)
            logger.info(f"User activated: {updated_user.email}")
            return {"message": "User activated successfully"}

    async def get_current_user(self, db: AsyncSession, token: str) -> UserResponse:
        """Get current user from access token"""
        user_id = verify_token(token)
        if not user_id:
            raise ServiceException("Invalid access token", 401)
        
        user = await self.user_repository.find_by_id(db, int(user_id))
        if not user or not user.is_active:
            raise ServiceException("User not found or inactive", 401)
        
        return self._to_user_response(user)
