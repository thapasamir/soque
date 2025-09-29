from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, ARRAY, JSON, Date, Index, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class EventType(enum.Enum):
    """Types of calendar events"""
    FESTIVAL = "festival"
    HOLIDAY = "holiday"
    OBSERVANCE = "observance"
    CUSTOM = "custom"
    RELIGIOUS = "religious"
    NATIONAL = "national"
    INTERNATIONAL = "international"


class CalendarEvent(Base):
    """Calendar event model for cultural events, festivals, and holidays"""
    __tablename__ = "calendar_events"

    # Core fields
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Date information
    event_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True)  # For multi-day events
    
    # Location information
    country_code = Column(String(10), nullable=True, index=True)  # ISO country code (e.g., 'NP', 'IN', 'US')
    region = Column(String(100), nullable=True)  # Optional region/state/province
    
    # Event classification (stored as string, validated with Python enum)
    event_type = Column(String(50), nullable=False, default=EventType.CUSTOM.value, index=True)
    
    # Recurring events
    is_recurring = Column(Boolean, default=True)  # Whether event repeats yearly
    recurrence_pattern = Column(JSON, nullable=True)  # For complex recurring patterns
    
    # Content suggestions
    suggested_hashtags = Column(ARRAY(String), nullable=True, default=[])  # Suggested hashtags for posts
    suggested_content_themes = Column(ARRAY(String), nullable=True, default=[])  # Content theme suggestions
    cultural_significance = Column(Text, nullable=True)  # Cultural context
    
    # Source information
    is_custom = Column(Boolean, default=False)  # Whether this is a user-created custom event (vs API-synced)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # User who created custom event (NULL for API events)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])
    post_associations = relationship("EventPostAssociation", back_populates="event", cascade="all, delete-orphan")
    user_event_links = relationship("UserEventLink", back_populates="event", cascade="all, delete-orphan")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_event_date_type', 'event_date', 'event_type'),
        Index('idx_country_date', 'country_code', 'event_date'),
    )
    
    def __repr__(self):
        return f"<CalendarEvent(id={self.id}, name='{self.name}', date={self.event_date})>"


class EventPostAssociation(Base):
    """Association between calendar events and posts"""
    __tablename__ = "event_post_associations"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("calendar_events.id", ondelete="CASCADE"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    
    # Association metadata
    association_type = Column(String(50), nullable=True)  # 'announcement', 'celebration', 'wrap-up', 'auto-draft'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    event = relationship("CalendarEvent", back_populates="post_associations")
    post = relationship("Post")
    
    def __repr__(self):
        return f"<EventPostAssociation(event_id={self.event_id}, post_id={self.post_id})>"


class UserEventLink(Base):
    """Junction table linking users to events (for tracking user-specific event data)"""
    __tablename__ = "user_event_links"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("calendar_events.id", ondelete="CASCADE"), nullable=False)
    
    # User-specific event data
    is_favorite = Column(Boolean, default=False)  # User marked as favorite
    is_hidden = Column(Boolean, default=False)  # User hidden this event
    notes = Column(Text, nullable=True)  # User's personal notes about this event
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    event = relationship("CalendarEvent", back_populates="user_event_links")
    
    # Unique constraint: one link per user-event pair
    __table_args__ = (
        Index('idx_user_event', 'user_id', 'event_id', unique=True),
    )
    
    def __repr__(self):
        return f"<UserEventLink(user_id={self.user_id}, event_id={self.event_id})>"


class UserCalendarPreferences(Base):
    """User preferences for calendar events"""
    __tablename__ = "user_calendar_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    
    # Country preferences
    country_codes = Column(ARRAY(String), nullable=False, default=[])  # Selected countries (ISO codes)
    
    # Event type filters
    event_types = Column(ARRAY(String), nullable=True, default=[])  # Filter by event types
    
    # Auto-draft settings
    auto_create_drafts = Column(Boolean, default=False)  # Auto-create draft posts for events
    auto_draft_event_types = Column(ARRAY(String), nullable=True, default=[])  # Event types to auto-draft
    
    # Notification settings
    notification_days_before = Column(Integer, default=7)  # Days before event to notify
    enable_notifications = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    
    def __repr__(self):
        return f"<UserCalendarPreferences(user_id={self.user_id}, countries={self.country_codes})>"

