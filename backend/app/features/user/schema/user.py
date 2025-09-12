"""
User schemas - Internal schemas and enums
"""
from enum import Enum
from pydantic import BaseModel, Field


# Essential enums only
class UserRole(str, Enum):
    """User role enum"""
    USER = "user"
    ADMIN = "admin"


# Internal schemas
class BlockUserDto(BaseModel):
    """Block user request - internal schema"""
    reason: str = Field(..., min_length=1)
    blocked_by: int


class TokenRefresh(BaseModel):
    """Token refresh request - internal schema"""
    refresh_token: str
