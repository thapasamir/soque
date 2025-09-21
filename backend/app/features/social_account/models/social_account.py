from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum, JSON, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class SocialPlatform(enum.Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"


class SocialAccountStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    ERROR = "error"


class SocialAccount(Base):
    __tablename__ = "social_accounts"
    __table_args__ = (
        UniqueConstraint('user_id', 'platform', name='unique_user_platform'),
    )

    # Core fields
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform = Column(Enum(SocialPlatform), nullable=False)
    platform_user_id = Column(String(255), nullable=False)  # Platform's user ID
    username = Column(String(255), nullable=False)  # Platform username/handle
    display_name = Column(String(255), nullable=True)  # Display name on platform
    
    # Authentication & tokens
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(DateTime(timezone=True), nullable=True)
    
    # Account status
    status = Column(Enum(SocialAccountStatus), default=SocialAccountStatus.ACTIVE)
    is_active = Column(Boolean, default=True)
    
    account_metadata = Column('metadata', JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="social_accounts")
    facebook_pages = relationship("FacebookPage", back_populates="social_account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<SocialAccount(platform={self.platform.value}, username={self.username})>"
