from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from app.features.posts.dto.request import PlatformConfig


class MediaResponse(BaseModel):
    """Media file response"""
    id: int
    media_type: str
    file_url: str
    file_name: Optional[str]
    file_size: Optional[int]
    mime_type: Optional[str]
    order_index: int


class PlatformPostResponse(BaseModel):
    """Platform-specific post response"""
    id: int
    platform: str
    social_account_id: int
    platform_post_id: Optional[str]
    status: str
    error_message: Optional[str]
    published_at: Optional[datetime]
    facebook_page_id: Optional[str]  # For Facebook posts (derived from platform_config for backward compatibility)
    platform_config: Optional[Dict[str, Any]]  # Full platform configuration (account_id, page_ids, etc.)


class PostResponse(BaseModel):
    """Post response"""
    id: int
    user_id: int
    title: str
    content: str
    caption: Optional[str]
    hashtags: List[str]
    status: str
    scheduled_at: Optional[datetime]
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Related data
    media: List[MediaResponse]
    platform_posts: List[PlatformPostResponse]
    
    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    """Paginated post list response"""
    posts: List[PostResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class MediaUploadResponse(BaseModel):
    """Media upload response"""
    file_id: str
    file_url: str
    file_name: str
    media_type: str
    file_size: int
    mime_type: str


class PostPublishResponse(BaseModel):
    """Post publication response"""
    post_id: int
    status: str
    task_id: Optional[str] = None  # Celery task ID for tracking
    platform_results: List[Dict[str, Any]]
    success_count: int
    error_count: int
    errors: List[str]
    message: Optional[str] = None  # Optional message for user


class PostStatsResponse(BaseModel):
    """Post statistics response"""
    total_posts: int
    draft_posts: int
    scheduled_posts: int
    published_posts: int
    failed_posts: int
    daily_stats: Optional[List[Dict[str, Any]]] = None  # Daily breakdown for charts
    platform_stats: Optional[Dict[str, Dict[str, int]]] = None  # Platform breakdown: {platform: {total: int, published: int}}


class BulkCreateResponse(BaseModel):
    """Bulk post creation response"""
    created_posts: List[PostResponse]
    success_count: int
    error_count: int
    errors: List[str]
