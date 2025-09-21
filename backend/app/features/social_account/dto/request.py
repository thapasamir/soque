"""
Request DTOs for social account operations
"""
from typing import Optional
from pydantic import BaseModel, Field
from app.features.social_account.models.social_account import SocialPlatform, SocialAccountStatus


class SocialAccountUpdateRequest(BaseModel):
    """DTO for updating social account settings"""
    is_active: Optional[bool] = Field(None, description="Account active status")
    status: Optional[SocialAccountStatus] = Field(None, description="Account status")


class OAuthInitiateRequest(BaseModel):
    """DTO for initiating OAuth flow"""
    platform: SocialPlatform = Field(..., description="Social media platform")
    redirect_uri: str = Field(..., description="OAuth redirect URI")
    scopes: Optional[str] = Field(None, description="Requested OAuth scopes")


class OAuthCallbackRequest(BaseModel):
    """DTO for OAuth callback"""
    platform: SocialPlatform = Field(..., description="Social media platform")
    code: str = Field(..., description="OAuth authorization code")
    state: str = Field(..., description="OAuth state parameter")
    redirect_uri: str = Field(..., description="OAuth redirect URI")
    error: Optional[str] = Field(None, description="OAuth error if any")
    error_description: Optional[str] = Field(None, description="OAuth error description")
