from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class FacebookPageResponse(BaseModel):
    """Facebook page response"""
    id: int
    social_account_id: int
    page_id: str
    name: str
    username: Optional[str]
    category: Optional[str]
    about: Optional[str]
    website: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    fan_count: Optional[int]
    talking_about_count: Optional[int]
    picture_url: Optional[str]
    cover_url: Optional[str]
    is_verified: bool
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    model_config = {"from_attributes": True}


class FacebookPageListResponse(BaseModel):
    """List of Facebook pages response"""
    pages: list[FacebookPageResponse]
    total: int


class FacebookPageSyncResponse(BaseModel):
    """Facebook page sync response"""
    synced_pages: list[FacebookPageResponse]
    total_synced: int
    message: str
