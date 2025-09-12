from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.features.user.controller.user import UserController
from app.features.user.services.user import UserService
from app.features.user.repository.user import UserRepository
from app.features.user.dto.request import (
    UserCreateRequest, UserUpdateRequest, UserLoginRequest, UserPasswordResetRequest,
    UserPasswordResetConfirmRequest, UserPasswordChangeRequest, UserSearchRequest
)
from app.features.user.schema.user import BlockUserDto, TokenRefresh
from app.middleware.auth import get_current_user, get_request_user

# Create router
router = APIRouter()


def get_user_controller() -> UserController:
    """Get user controller with dependencies"""
    user_repository = UserRepository()
    user_service = UserService(user_repository)
    return UserController(user_service)


# Public routes (Authentication)
@router.post("/register", response_model=dict)
async def register_user(
    user_data: UserCreateRequest,
    db: AsyncSession = Depends(get_async_db),
    controller: UserController = Depends(get_user_controller)
):
    """Register a new user"""
    return await controller.register(db, user_data)


@router.post("/login", response_model=dict)
async def login_user(
    login_data: UserLoginRequest,
    db: AsyncSession = Depends(get_async_db),
    controller: UserController = Depends(get_user_controller)
):
    """Login user"""
    return await controller.login(db, login_data)


@router.post("/forgot-password", response_model=dict)
async def forgot_password(
    forgot_data: UserPasswordResetRequest,
    db: AsyncSession = Depends(get_async_db),
    controller: UserController = Depends(get_user_controller)
):
    """Handle forgot password request"""
    return await controller.forgot_password(db, forgot_data)


@router.post("/reset-password/{user_id}", response_model=dict)
async def reset_password(
    user_id: int,
    reset_data: UserPasswordResetConfirmRequest,
    db: AsyncSession = Depends(get_async_db),
    controller: UserController = Depends(get_user_controller)
):
    """Reset user password with OTP"""
    return await controller.reset_password(db, user_id, reset_data)


@router.post("/refresh", response_model=dict)
async def refresh_token(
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_async_db),
    controller: UserController = Depends(get_user_controller)
):
    """Refresh access token"""
    return await controller.refresh_token(db, token_data)


@router.post("/logout", response_model=dict)
async def logout_user():
    """Logout user (client-side token removal)"""
    return {"message": "Logged out successfully"}


# Protected routes (require authentication)
@router.get("/me", response_model=dict)
async def get_current_user_info(
    request: Request,
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Get current user information"""
    return await controller.get_current_user(request)


@router.get("/", response_model=dict)
async def get_users(
    filters: UserSearchRequest = Depends(),
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Get users with pagination and filters (Admin only)"""
    return await controller.get_users(db, filters)


@router.get("/{user_id}", response_model=dict)
async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Get user by ID (Admin only)"""
    return await controller.get_user_by_id(db, user_id)


@router.put("/{user_id}", response_model=dict)
async def update_user(
    request: Request,
    user_id: int,
    user_data: UserUpdateRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Update user profile (User can only update their own profile)"""
    return await controller.update_user(db, request, user_id, user_data)


@router.post("/{user_id}/change-password", response_model=dict)
async def change_password(
    request: Request,
    user_id: int,
    password_data: UserPasswordChangeRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Change user password (User can only change their own password)"""
    return await controller.change_password(db, request, user_id, password_data)


@router.post("/{user_id}/block", response_model=dict)
async def block_user(
    user_id: int,
    block_data: BlockUserDto,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Block user (Admin only)"""
    return await controller.block_user(db, user_id, block_data)


@router.post("/{user_id}/unblock", response_model=dict)
async def unblock_user(
    user_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Unblock user (Admin only)"""
    return await controller.unblock_user(db, user_id)


@router.post("/{user_id}/deactivate", response_model=dict)
async def deactivate_user(
    user_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Deactivate user (Admin only)"""
    return await controller.deactivate_user(db, user_id)


@router.post("/{user_id}/activate", response_model=dict)
async def activate_user(
    user_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user = Depends(get_current_user),
    controller: UserController = Depends(get_user_controller)
):
    """Activate user (Admin only)"""
    return await controller.activate_user(db, user_id)
