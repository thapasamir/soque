from typing import List, Optional, Union, Literal
from datetime import datetime
from pydantic import BaseModel, Field, validator


class FacebookPlatformConfig(BaseModel):
    """Facebook platform configuration"""
    type: Literal["facebook"] = "facebook"
    account_id: int = Field(..., description="Social account ID")
    page_ids: List[str] = Field(..., min_items=1, description="Facebook page IDs to post to")


class InstagramPlatformConfig(BaseModel):
    """Instagram platform configuration"""
    type: Literal["instagram"] = "instagram"
    account_id: int = Field(..., description="Social account ID")
    # Future Instagram-specific configuration fields can be added here


class TwitterPlatformConfig(BaseModel):
    """Twitter platform configuration"""
    type: Literal["twitter"] = "twitter"
    account_id: int = Field(..., description="Social account ID")
    # Future Twitter-specific configuration fields can be added here


# Union type for all platform configurations
PlatformConfig = Union[FacebookPlatformConfig, InstagramPlatformConfig, TwitterPlatformConfig]


class PlatformTarget(BaseModel):
    """Target platform for posting"""
    platform: str = Field(..., description="Platform name (facebook, instagram, twitter)")
    platform_config: PlatformConfig = Field(..., description="Platform-specific configuration")
    
    @validator('platform_config')
    def validate_platform_config(cls, v, values):
        """Validate platform config matches platform type"""
        platform = values.get('platform')
        config_type = v.type if hasattr(v, 'type') else None
        
        if platform == 'facebook':
            if config_type != 'facebook':
                raise ValueError("Platform config type must be 'facebook' for Facebook platform")
            if not hasattr(v, 'page_ids') or not v.page_ids:
                raise ValueError("Facebook platform config requires at least one page_id")
        elif platform == 'instagram':
            if config_type != 'instagram':
                raise ValueError("Platform config type must be 'instagram' for Instagram platform")
        elif platform == 'twitter':
            if config_type != 'twitter':
                raise ValueError("Platform config type must be 'twitter' for Twitter platform")
        
        return v


class MediaFile(BaseModel):
    """Media file reference"""
    file_id: str = Field(..., description="Uploaded file ID")
    file_url: str = Field(..., description="File URL")
    media_type: str = Field(..., description="Media type (image, video)")
    file_name: Optional[str] = Field(None, description="Original filename")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    mime_type: Optional[str] = Field(None, description="MIME type")


class CreatePostRequest(BaseModel):
    """Request to create a new post"""
    title: str = Field(..., min_length=1, max_length=255, description="Post title")
    content: str = Field(..., min_length=1, max_length=63000, description="Post content")
    caption: Optional[str] = Field(None, max_length=2200, description="Social media caption")
    hashtags: List[str] = Field(default=[], max_items=30, description="List of hashtags")
    platforms: Optional[List[PlatformTarget]] = Field(None, description="Target platforms (optional, can be added later)")
    media_files: Optional[List[MediaFile]] = Field(None, max_items=10, description="Media attachments")
    scheduled_at: Optional[datetime] = Field(None, description="Schedule publication time")
    organization_id: Optional[int] = Field(None, description="Organization ID (optional, for organization posts)")
    
    @validator('hashtags')
    def validate_hashtags(cls, v):
        """Validate hashtag format"""
        if not v:
            return v
            
        validated_hashtags = []
        for hashtag in v:
            # Remove any existing # and add it back
            clean_tag = hashtag.strip().lstrip('#')
            if clean_tag:
                # Validate hashtag format (alphanumeric and underscore only)
                if clean_tag.replace('_', '').isalnum():
                    validated_hashtags.append(f"#{clean_tag}")
                else:
                    raise ValueError(f"Invalid hashtag format: {hashtag}")
        
        return validated_hashtags
    
    @validator('scheduled_at')
    def validate_scheduled_time(cls, v):
        """Validate scheduled time is in the future"""
        if v is not None:
            if v <= datetime.utcnow():
                raise ValueError("Scheduled time must be in the future")
            # Don't allow scheduling more than 1 year ahead
            max_future = datetime.utcnow().replace(year=datetime.utcnow().year + 1)
            if v > max_future:
                raise ValueError("Cannot schedule more than 1 year in advance")
        return v


class UpdatePostRequest(BaseModel):
    """Request to update an existing post"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1, max_length=63000)
    caption: Optional[str] = Field(None, max_length=2200)
    hashtags: Optional[List[str]] = Field(None, max_items=30)
    platforms: Optional[List[PlatformTarget]] = Field(None, description="Update target platforms (empty list removes all platforms, None keeps existing)")
    media_files: Optional[List[MediaFile]] = Field(None, max_items=10, description="Update media attachments")
    scheduled_at: Optional[datetime] = None
    
    @validator('hashtags')
    def validate_hashtags(cls, v):
        """Validate hashtag format"""
        if v is None:
            return v
        return CreatePostRequest.validate_hashtags(v)
    
    @validator('scheduled_at')
    def validate_scheduled_time(cls, v):
        """Validate scheduled time"""
        if v is not None:
            return CreatePostRequest.validate_scheduled_time(v)
        return v


class BulkCreatePostRequest(BaseModel):
    """Request to create multiple posts"""
    posts: List[CreatePostRequest] = Field(..., min_items=1, max_items=50, description="List of posts to create")


class MediaUploadRequest(BaseModel):
    """Request for media upload metadata"""
    filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type")
    file_size: int = Field(..., gt=0, description="File size in bytes")
    
    @validator('content_type')
    def validate_content_type(cls, v):
        """Validate supported media types"""
        allowed_types = [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'video/mp4', 'video/avi', 'video/mov', 'video/wmv'
        ]
        if v.lower() not in allowed_types:
            raise ValueError(f"Unsupported media type: {v}")
        return v.lower()
    
    @validator('file_size')
    def validate_file_size(cls, v):
        """Validate file size limits"""
        max_file_size = 100 * 1024 * 1024  # 100MB for all files
        
        if v > max_file_size:
            raise ValueError("File size too large (max 100MB)")
        return v


class PostQueryParams(BaseModel):
    """Query parameters for post listing"""
    status: Optional[str] = None
    platform: Optional[str] = None
    scheduled_from: Optional[datetime] = None
    scheduled_to: Optional[datetime] = None
    search: Optional[str] = None
    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)
