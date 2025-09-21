"""
Response DTOs for social account operations
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from app.features.social_account.models.social_account import SocialPlatform, SocialAccountStatus


class SocialAccountResponse(BaseModel):
    """DTO for social account response"""
    id: int = Field(..., description="Account ID")
    platform: SocialPlatform = Field(..., description="Social media platform")
    platform_user_id: str = Field(..., description="Platform user ID")
    username: str = Field(..., description="Platform username")
    display_name: Optional[str] = Field(None, description="Display name")
    status: SocialAccountStatus = Field(..., description="Account status")
    is_active: bool = Field(..., description="Account active status")
    account_metadata: Optional[Dict[str, Any]] = Field(None, description="Rich metadata for the account")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }




class SocialPlatformStatsResponse(BaseModel):
    """DTO for platform statistics"""
    platform: SocialPlatform = Field(..., description="Social media platform")
    total_accounts: int = Field(..., description="Total connected accounts")
    active_accounts: int = Field(..., description="Active accounts")
    inactive_accounts: int = Field(..., description="Inactive accounts")
    error_accounts: int = Field(..., description="Accounts with errors")


class SocialAccountSummaryResponse(BaseModel):
    """DTO for user's social accounts summary"""
    total_accounts: int = Field(..., description="Total connected accounts")
    platforms: List[SocialPlatformStatsResponse] = Field(..., description="Platform breakdown")
    recent_connections: List[SocialAccountResponse] = Field(..., description="Recently connected accounts")


class OAuthInitiateResponse(BaseModel):
    """DTO for OAuth initiation response"""
    authorization_url: str = Field(..., description="OAuth authorization URL")
    state: str = Field(..., description="OAuth state parameter")
    platform: SocialPlatform = Field(..., description="Social media platform")


class OAuthCallbackResponse(BaseModel):
    """DTO for OAuth callback response"""
    success: bool = Field(..., description="Whether OAuth was successful")
    account: Optional[SocialAccountResponse] = Field(None, description="Connected account details")
    error: Optional[str] = Field(None, description="Error message if failed")
    message: str = Field(..., description="Response message")
