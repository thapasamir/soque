"""
Response DTOs for organization frontend consumption
"""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class OrganizationResponse(BaseModel):
    """DTO for organization response - public organization information"""
    id: int = Field(..., description="Organization ID")
    name: str = Field(..., max_length=255, description="Organization name")
    description: Optional[str] = Field(None, description="Organization description")
    email: str = Field(..., max_length=255, description="Organization email")
    is_active: bool = Field(..., description="Organization active status")
    is_blocked: bool = Field(..., description="Organization blocked status")
    created_at: datetime = Field(..., description="Organization creation date")
    updated_at: Optional[datetime] = Field(None, description="Last update date")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class OrganizationMemberUserResponse(BaseModel):
    """DTO for user information in organization member response"""
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    username: str = Field(..., description="Username")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    is_active: bool = Field(..., description="Account active status")
    is_verified: bool = Field(..., description="Email verification status")
    phone_number: Optional[str] = Field(None, description="Phone number")

    class Config:
        from_attributes = True


class OrganizationMemberResponse(BaseModel):
    """DTO for organization member response"""
    id: int = Field(..., description="Member ID")
    organization_id: int = Field(..., description="Organization ID")
    user_id: int = Field(..., description="User ID")
    role: str = Field(..., description="Member role")
    status: str = Field(..., description="Member status: pending, accepted, rejected")
    joined_at: Optional[datetime] = Field(None, description="Join date")
    invited_at: Optional[datetime] = Field(None, description="Invitation date")
    is_active: bool = Field(..., description="Member active status")
    user: Optional[OrganizationMemberUserResponse] = Field(None, description="User information")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class OrganizationSimpleResponse(BaseModel):
    """Simplified DTO for public organization listing - only id and name"""
    id: int = Field(..., description="Organization ID")
    name: str = Field(..., max_length=255, description="Organization name")

    class Config:
        from_attributes = True


class OrganizationListResponse(BaseModel):
    """DTO for organization list response with pagination"""
    organizations: List[OrganizationResponse] = Field(..., description="List of organizations")
    pagination: Dict[str, Any] = Field(..., description="Pagination information")


class OrganizationSimpleListResponse(BaseModel):
    """DTO for public organization list response with pagination - only id and name"""
    organizations: List[OrganizationSimpleResponse] = Field(..., description="List of organizations")
    pagination: Dict[str, Any] = Field(..., description="Pagination information")


class OrganizationCreateResponse(BaseModel):
    """DTO for organization creation response - includes organization and new access token"""
    organization: OrganizationResponse = Field(..., description="Created organization")
    access_token: str = Field(..., description="New access token with organization_id")
    token_type: str = Field(default="bearer", description="Token type")


class OrganizationJoinResponse(BaseModel):
    """DTO for organization join response"""
    success: bool = Field(..., description="Join operation success")
    message: str = Field(..., description="Response message")
    organization: OrganizationResponse = Field(..., description="Organization information")


class OrganizationLeaveResponse(BaseModel):
    """DTO for organization leave response"""
    success: bool = Field(..., description="Leave operation success")
    message: str = Field(..., description="Response message")


class OrganizationInvitationResponse(BaseModel):
    """DTO for invitation response"""
    success: bool = Field(..., description="Invitation operation success")
    message: str = Field(..., description="Response message")
    member: OrganizationMemberResponse = Field(..., description="Organization member information")


class OrganizationInvitationActionResponse(BaseModel):
    """DTO for invitation action (accept/reject) response"""
    success: bool = Field(..., description="Action success")
    message: str = Field(..., description="Response message")
    member: OrganizationMemberResponse = Field(..., description="Updated organization member information")
