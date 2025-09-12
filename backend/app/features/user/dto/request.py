"""
Request DTOs for frontend validation
"""
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, validator

from app.shared.validators import validate_password_strength, validate_username_format


class OrganizationRegistrationData(BaseModel):
    """Organization data for user registration"""
    action: str = Field(..., description="'create' or 'join'")
    organization_id: Optional[int] = Field(None, description="Organization ID if joining")
    organization_name: Optional[str] = Field(None, max_length=255, description="Organization name if creating")
    organization_email: Optional[str] = Field(None, max_length=255, description="Organization email if creating")
    organization_description: Optional[str] = Field(None, description="Organization description if creating")
    
    @validator('action')
    def validate_action(cls, v):
        if v not in ['create', 'join']:
            raise ValueError("Action must be 'create' or 'join'")
        return v
    
    @validator('organization_id')
    def validate_organization_id(cls, v, values):
        if values.get('action') == 'join' and not v:
            raise ValueError("organization_id is required when action is 'join'")
        return v
    
    @validator('organization_name')
    def validate_organization_name(cls, v, values):
        if values.get('action') == 'create' and not v:
            raise ValueError("organization_name is required when action is 'create'")
        return v
    
    @validator('organization_email')
    def validate_organization_email(cls, v, values):
        if values.get('action') == 'create' and not v:
            raise ValueError("organization_email is required when action is 'create'")
        return v


class UserCreateRequest(BaseModel):
    """DTO for creating a new user - frontend validation"""
    email: EmailStr = Field(..., max_length=255, description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    password: str = Field(..., min_length=8, max_length=100, description="User password")
    first_name: str = Field(..., max_length=100, description="User's first name")
    last_name: str = Field(..., max_length=100, description="User's last name")
    phone_number: Optional[str] = Field(None, max_length=20, description="Phone number")
    organization: Optional[OrganizationRegistrationData] = Field(None, description="Organization data for registration")

    @validator('username')
    def validate_username(cls, v):
        return validate_username_format(v)

    @validator('password')
    def validate_password(cls, v):
        return validate_password_strength(v)


class UserUpdateRequest(BaseModel):
    """DTO for updating user information - frontend validation"""
    first_name: Optional[str] = Field(None, max_length=100, description="User's first name")
    last_name: Optional[str] = Field(None, max_length=100, description="User's last name")
    phone_number: Optional[str] = Field(None, max_length=20, description="Phone number")


class UserLoginRequest(BaseModel):
    """DTO for user login - frontend validation"""
    email: EmailStr = Field(..., max_length=255, description="User email address")
    password: str = Field(..., min_length=1, max_length=100, description="User password")
    remember_me: bool = Field(False, description="Remember user login")


class UserPasswordChangeRequest(BaseModel):
    """DTO for changing password - frontend validation"""
    current_password: str = Field(..., min_length=1, max_length=100, description="Current password")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password")

    @validator('new_password')
    def validate_new_password(cls, v):
        return validate_password_strength(v)


class UserPasswordResetRequest(BaseModel):
    """DTO for password reset request - frontend validation"""
    email: EmailStr = Field(..., max_length=255, description="User email address")


class UserPasswordResetConfirmRequest(BaseModel):
    """DTO for password reset confirmation - frontend validation"""
    token: str = Field(..., min_length=1, description="Reset token")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password")

    @validator('new_password')
    def validate_new_password(cls, v):
        return validate_password_strength(v)


class UserSearchRequest(BaseModel):
    """DTO for user search - frontend validation"""
    query: Optional[str] = Field(None, max_length=100, description="Search query")
    is_verified: Optional[bool] = Field(None, description="Filter by verification status")
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(10, ge=1, le=100, description="Number of results")
