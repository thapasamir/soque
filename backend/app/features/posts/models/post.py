from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum, ARRAY, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class PostStatus(enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MediaType(enum.Enum):
    IMAGE = "image"
    VIDEO = "video"


class PlatformPostStatus(enum.Enum):
    PENDING = "pending"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    DELETED = "deleted"


class Post(Base):
    __tablename__ = "posts"

    # Core fields
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)  # Optional organization
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    caption = Column(Text, nullable=True)  # For social media platforms
    hashtags = Column(ARRAY(String), nullable=True, default=[])  # Array of hashtags
    
    # Status and scheduling
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT)
    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="posts")
    media = relationship("PostMedia", back_populates="post", cascade="all, delete-orphan")
    platform_posts = relationship("PlatformPost", back_populates="post", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Post(id={self.id}, title='{self.title}', status={self.status.value})>"


class PostMedia(Base):
    __tablename__ = "post_media"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    media_type = Column(Enum(MediaType), nullable=False)
    file_url = Column(Text, nullable=False)
    file_name = Column(String(255), nullable=True)
    file_size = Column(Integer, nullable=True)  # Size in bytes
    mime_type = Column(String(100), nullable=True)
    order_index = Column(Integer, default=0)  # For ordering multiple media files
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    post = relationship("Post", back_populates="media")
    
    def __repr__(self):
        return f"<PostMedia(id={self.id}, type={self.media_type.value}, file={self.file_name})>"


class PlatformPost(Base):
    __tablename__ = "platform_posts"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    
    # Platform configuration - stores the full platform_config from PlatformTarget
    # This allows flexibility for different platforms (Facebook, Instagram, LinkedIn, TikTok, etc.)
    # Each platform can have different identifier structures stored in this JSON
    # Example: {"type": "facebook", "account_id": 1, "page_ids": ["page1", "page2"]}
    platform_config = Column(JSON, nullable=False)  # Stores platform-specific config (account_id, page_ids, etc.)
    
    # Denormalized fields for easy querying and relationships (derived from platform_config)
    social_account_id = Column(Integer, ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)  # Maps to platform_config.account_id
    platform = Column(String(50), nullable=False)  # facebook, instagram, etc.
    
    # Result field - ID returned from platform API after successful publish (not part of input config)
    platform_post_id = Column(String(255), nullable=True)  # ID from platform API (Facebook/Instagram post ID)
    
    # Status and error tracking
    status = Column(Enum(PlatformPostStatus), default=PlatformPostStatus.PENDING)
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    post = relationship("Post", back_populates="platform_posts")
    social_account = relationship("SocialAccount")
    
    def __repr__(self):
        return f"<PlatformPost(id={self.id}, platform={self.platform}, status={self.status.value})>"
