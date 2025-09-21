from typing import Optional, Literal
from pydantic import BaseModel


class ProfileInfo(BaseModel):
    """Basic profile information for any platform"""
    profile_picture_url: Optional[str] = None
    verified: Optional[bool] = False
    external_url: Optional[str] = None


class Statistics(BaseModel):
    """Basic statistics for any platform"""
    follower_count: Optional[int] = None
    fan_count: Optional[int] = None  # Facebook pages


class BusinessInfo(BaseModel):
    """Basic business information"""
    category: Optional[str] = None


class PlatformSpecific(BaseModel):
    """Platform-specific data"""
    platform_id: str
    username: Optional[str] = None
    account_type: Optional[str] = None  # For Instagram: BUSINESS, CREATOR, or None


class SocialAccountMetadata(BaseModel):
    """Simplified metadata structure for all social platforms"""
    profile_info: ProfileInfo
    statistics: Statistics
    business_info: BusinessInfo
    platform_specific: PlatformSpecific
    last_updated: str
    data_source: str
