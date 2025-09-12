"""
Response DTOs for frontend consumption
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """DTO for user response - public user information"""
    id: int = Field(..., description="User ID")
    email: str = Field(..., max_length=255, description="User email")
    username: str = Field(..., max_length=50, description="Username")
    first_name: str = Field(..., max_length=100, description="First name")
    last_name: str = Field(..., max_length=100, description="Last name")
    is_active: bool = Field(..., description="Account active status")
    is_verified: bool = Field(..., description="Email verification status")
    created_at: datetime = Field(..., description="Account creation date")
    updated_at: Optional[datetime] = Field(None, description="Last update date")
    phone_number: Optional[str] = Field(None, max_length=20, description="Phone number")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class UserAuthResponse(BaseModel):
    """DTO for authentication response"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field("bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")


class UserListResponse(BaseModel):
    """DTO for user list response"""
    users: List[UserResponse] = Field(..., description="List of users")
    total: int = Field(..., description="Total number of users")
    page: int = Field(..., description="Current page number")
    limit: int = Field(..., description="Number of users per page")
    pages: int = Field(..., description="Total number of pages")


class UserSearchResponse(BaseModel):
    """DTO for user search response"""
    users: List[UserResponse] = Field(..., description="Search results")
    total: int = Field(..., description="Total number of results")
    query: str = Field(..., description="Search query")
    limit: int = Field(..., description="Number of results per page")
    offset: int = Field(..., description="Number of results skipped")


class UserStatsResponse(BaseModel):
    """DTO for user statistics response"""
    total_users: int = Field(..., description="Total number of users")
    active_users: int = Field(..., description="Number of active users")
    verified_users: int = Field(..., description="Number of verified users")
    new_users_today: int = Field(..., description="New users today")
    new_users_this_week: int = Field(..., description="New users this week")
    new_users_this_month: int = Field(..., description="New users this month")
