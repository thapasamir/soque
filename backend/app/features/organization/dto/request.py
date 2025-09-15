"""
Request DTOs for organization frontend validation
"""
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, validator


class OrganizationCreateRequest(BaseModel):
    """DTO for creating a new organization - frontend validation"""
    name: str = Field(..., min_length=2, max_length=255, description="Organization name")
    description: Optional[str] = Field(None, max_length=1000, description="Organization description")
    email: EmailStr = Field(..., max_length=255, description="Organization email address")

    @validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError('Organization name cannot be empty')
        return v.strip()


class OrganizationUpdateRequest(BaseModel):
    """DTO for updating organization information - frontend validation"""
    name: Optional[str] = Field(None, min_length=2, max_length=255, description="Organization name")
    description: Optional[str] = Field(None, max_length=1000, description="Organization description")
    email: Optional[EmailStr] = Field(None, max_length=255, description="Organization email address")

    @validator('name')
    def validate_name(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Organization name cannot be empty')
        return v.strip() if v else v


class OrganizationJoinRequest(BaseModel):
    """DTO for joining an organization - frontend validation"""
    organization_id: int = Field(..., description="Organization ID to join")


class OrganizationLeaveRequest(BaseModel):
    """DTO for leaving an organization - frontend validation"""
    organization_id: int = Field(..., description="Organization ID to leave")


class OrganizationListRequest(BaseModel):
    """DTO for organization list with search, filter, and pagination - frontend validation"""
    # Search
    search: Optional[str] = Field(None, min_length=1, max_length=100, description="Search query for name/description")
    
    # Filters
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    is_blocked: Optional[bool] = Field(None, description="Filter by blocked status")
    
    # Sorting
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: str = Field("desc", description="Sort order (asc/desc)")
    
    # Pagination
    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(10, ge=1, le=100, description="Number of results per page")
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


class OrganizationInviteRequest(BaseModel):
    """DTO for inviting a user to an organization"""
    user_id: int = Field(..., description="User ID to invite")
    role: str = Field("member", description="Role for the invited user (default: member)")
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['admin', 'member', 'viewer']:
            raise ValueError("Role must be 'admin', 'member', or 'viewer'")
        return v


class OrganizationInvitationActionRequest(BaseModel):
    """DTO for accepting or rejecting an invitation"""
    member_id: int = Field(..., description="Organization member ID (invitation ID)")
    action: str = Field(..., description="Action: 'accept' or 'reject'")
    
    @validator('action')
    def validate_action(cls, v):
        if v not in ['accept', 'reject']:
            raise ValueError("Action must be 'accept' or 'reject'")
        return v


class OrganizationMemberRoleUpdateRequest(BaseModel):
    """DTO for updating organization member role"""
    role: str = Field(..., description="New role: 'admin' or 'member'")
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['admin', 'member', 'viewer']:
            raise ValueError("Role must be 'admin', 'member', or 'viewer'")
        return v
