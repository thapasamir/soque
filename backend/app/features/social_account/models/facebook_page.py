from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class FacebookPage(Base):
    __tablename__ = "facebook_pages"

    # Core fields
    id = Column(Integer, primary_key=True, index=True)
    social_account_id = Column(Integer, ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False)
    page_id = Column(String(255), nullable=False, unique=True)  # Facebook page ID
    name = Column(String(255), nullable=False)  # Page name
    username = Column(String(255), nullable=True)  # Page username/handle
    category = Column(String(255), nullable=True)  # Page category
    
    # Page details
    about = Column(Text, nullable=True)
    website = Column(String(500), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    
    # Page metrics
    fan_count = Column(Integer, nullable=True)  # Number of followers
    talking_about_count = Column(Integer, nullable=True)  # Engagement metric
    
    # Page media
    picture_url = Column(Text, nullable=True)  # Profile picture URL
    cover_url = Column(Text, nullable=True)  # Cover photo URL
    
    # Page status
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)  # Whether we can post to this page
    
    # Access token for this specific page
    page_access_token = Column(Text, nullable=False)  # Page-specific access token
    
    # Additional metadata
    page_metadata = Column(JSON, nullable=True)  # Store additional page info
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    social_account = relationship("SocialAccount", back_populates="facebook_pages")
    
    def __repr__(self):
        return f"<FacebookPage(id={self.page_id}, name='{self.name}')>"
