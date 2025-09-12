from typing import Dict, Any
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.user.services.user import UserService
from app.features.user.dto.request import (
    UserCreateRequest, UserUpdateRequest, UserLoginRequest, UserPasswordResetRequest,
    UserPasswordResetConfirmRequest, UserPasswordChangeRequest, UserSearchRequest
)
from app.features.user.schema.user import BlockUserDto, TokenRefresh
from app.shared.response import ServerResponse
from app.middleware.auth import get_request_user


class UserController:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    # Authentication endpoints
    async def register(self, db: AsyncSession, user_data: UserCreateRequest) -> Dict[str, Any]:
        """Register a new user"""
        result = await self.user_service.register(db, user_data)
        return ServerResponse.success(result, "Registration successful").to_dict()

    async def login(self, db: AsyncSession, login_data: UserLoginRequest) -> Dict[str, Any]:
        """Login user"""
        result = await self.user_service.login(db, login_data)
        return ServerResponse.success(result, "Login successful").to_dict()

    async def forgot_password(self, db: AsyncSession, forgot_data: UserPasswordResetRequest) -> Dict[str, Any]:
        """Handle forgot password request"""
        result = await self.user_service.forgot_password(db, forgot_data)
        return ServerResponse.success(result, "Password reset instructions sent").to_dict()

    async def reset_password(self, db: AsyncSession, user_id: int, reset_data: UserPasswordResetConfirmRequest) -> Dict[str, Any]:
        """Reset user password with OTP"""
        result = await self.user_service.reset_password(db, user_id, reset_data)
        return ServerResponse.success(result, "Password reset successful").to_dict()

    async def refresh_token(self, db: AsyncSession, token_data: TokenRefresh) -> Dict[str, Any]:
        """Refresh access token"""
        result = await self.user_service.refresh_token(db, token_data.refresh_token)
        return ServerResponse.success(result, "Token refreshed successfully").to_dict()

    async def get_current_user(self, request: Request) -> Dict[str, Any]:
        """Get current user info"""
        current_user = get_request_user(request)
        result = self.user_service._to_user_response(current_user)
        return ServerResponse.success(result, "User information retrieved successfully").to_dict()

    # User management endpoints
    async def get_user_by_id(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Get user by ID"""
        user = await self.user_service.get_user_by_id(db, user_id)
        return ServerResponse.success(user, "User retrieved successfully").to_dict()

    async def update_user(self, db: AsyncSession, request: Request, user_id: int, user_data: UserUpdateRequest) -> Dict[str, Any]:
        """Update user profile"""
        current_user = get_request_user(request)
        result = await self.user_service.update_user(db, user_id, user_data, current_user)
        return ServerResponse.success(result, "User updated successfully").to_dict()

    async def change_password(
        self, db: AsyncSession, request: Request, user_id: int, password_data: UserPasswordChangeRequest
    ) -> Dict[str, Any]:
        """Change user password"""
        current_user = get_request_user(request)
        result = await self.user_service.change_password(db, user_id, password_data, current_user)
        return ServerResponse.success(result, "Password changed successfully").to_dict()

    async def get_users(self, db: AsyncSession, filters: UserSearchRequest) -> Dict[str, Any]:
        """Get users with pagination and filters"""
        result = await self.user_service.get_users(db, filters)
        return ServerResponse.success(result, "Users retrieved successfully").to_dict()

    async def block_user(self, db: AsyncSession, user_id: int, block_data: BlockUserDto) -> Dict[str, Any]:
        """Block user"""
        result = await self.user_service.block_user(db, user_id, block_data)
        return ServerResponse.success(result, "User blocked successfully").to_dict()

    async def unblock_user(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Unblock user"""
        result = await self.user_service.unblock_user(db, user_id)
        return ServerResponse.success(result, "User unblocked successfully").to_dict()

    async def deactivate_user(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Deactivate user"""
        result = await self.user_service.deactivate_user(db, user_id)
        return ServerResponse.success(result, "User deactivated successfully").to_dict()

    async def activate_user(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Activate user"""
        result = await self.user_service.activate_user(db, user_id)
        return ServerResponse.success(result, "User activated successfully").to_dict()
