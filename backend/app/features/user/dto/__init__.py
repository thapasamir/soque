"""
User DTOs module - Clean separation for frontend validation and responses
"""
from .request import (
    UserCreateRequest,
    UserUpdateRequest,
    UserLoginRequest,
    UserPasswordChangeRequest,
    UserPasswordResetRequest,
    UserPasswordResetConfirmRequest,
    UserSearchRequest
)
from .response import (
    UserResponse,
    UserAuthResponse,
    UserListResponse,
    UserSearchResponse,
    UserStatsResponse
)

__all__ = [
    # Request DTOs
    "UserCreateRequest",
    "UserUpdateRequest", 
    "UserLoginRequest",
    "UserPasswordChangeRequest",
    "UserPasswordResetRequest",
    "UserPasswordResetConfirmRequest",
    "UserSearchRequest",
    # Response DTOs
    "UserResponse",
    "UserAuthResponse",
    "UserListResponse",
    "UserSearchResponse",
    "UserStatsResponse"
]
