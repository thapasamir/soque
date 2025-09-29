"""
Request DTOs for calendar feature
"""
from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, validator


class CalendarEventCreateRequest(BaseModel):
    """DTO for creating a calendar event"""
    name: str = Field(..., min_length=1, max_length=255, description="Event name")
    description: Optional[str] = Field(None, description="Event description")
    event_date: date = Field(..., description="Event date")
    end_date: Optional[date] = Field(None, description="End date for multi-day events")
    country_code: Optional[str] = Field(None, max_length=10, description="ISO country code (e.g., 'NP', 'IN', 'US')")
    region: Optional[str] = Field(None, max_length=100, description="Region/state/province")
    event_type: str = Field(..., description="Event type: festival, holiday, observance, custom, religious, national, international")
    is_recurring: bool = Field(True, description="Whether event repeats yearly")
    suggested_hashtags: Optional[List[str]] = Field(None, description="Suggested hashtags")
    suggested_content_themes: Optional[List[str]] = Field(None, description="Content theme suggestions")
    cultural_significance: Optional[str] = Field(None, description="Cultural context")

    @validator('event_type')
    def validate_event_type(cls, v):
        valid_types = ['festival', 'holiday', 'observance', 'custom', 'religious', 'national', 'international']
        if v not in valid_types:
            raise ValueError(f"Event type must be one of: {', '.join(valid_types)}")
        return v

    @validator('end_date')
    def validate_end_date(cls, v, values):
        if v and 'event_date' in values and v < values['event_date']:
            raise ValueError("End date must be after or equal to event date")
        return v


class CalendarEventUpdateRequest(BaseModel):
    """DTO for updating a calendar event"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: Optional[date] = None
    end_date: Optional[date] = None
    country_code: Optional[str] = Field(None, max_length=10)
    region: Optional[str] = Field(None, max_length=100)
    event_type: Optional[str] = None
    is_recurring: Optional[bool] = None
    suggested_hashtags: Optional[List[str]] = None
    suggested_content_themes: Optional[List[str]] = None
    cultural_significance: Optional[str] = None

    @validator('event_type')
    def validate_event_type(cls, v):
        if v is not None:
            valid_types = ['festival', 'holiday', 'observance', 'custom', 'religious', 'national', 'international']
            if v not in valid_types:
                raise ValueError(f"Event type must be one of: {', '.join(valid_types)}")
        return v


class CalendarEventListRequest(BaseModel):
    """DTO for listing calendar events with filters"""
    # Date filters
    start_date: Optional[date] = Field(None, description="Start date for filtering events")
    end_date: Optional[date] = Field(None, description="End date for filtering events")
    
    # Location filters
    country_codes: Optional[List[str]] = Field(None, description="Filter by country codes")
    region: Optional[str] = Field(None, description="Filter by region")
    
    # Event type filters
    event_types: Optional[List[str]] = Field(None, description="Filter by event types")
    
    # Search
    search: Optional[str] = Field(None, description="Search in event name/description")
    
    # Pagination
    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(50, ge=1, le=100, description="Items per page")
    
    # Sorting
    sort_by: str = Field("event_date", description="Sort field")
    sort_order: str = Field("asc", description="Sort order (asc/desc)")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


class CalendarEventCreatePostRequest(BaseModel):
    """DTO for creating a post from a calendar event"""
    event_id: int = Field(..., description="Calendar event ID")
    title: Optional[str] = Field(None, max_length=255, description="Post title (auto-generated if not provided)")
    content: Optional[str] = Field(None, description="Post content (auto-generated if not provided)")
    caption: Optional[str] = Field(None, max_length=2200, description="Social media caption")
    hashtags: Optional[List[str]] = Field(None, description="Hashtags (event hashtags added if not provided)")
    platforms: Optional[List[dict]] = Field(None, description="Target platforms")
    scheduled_at: Optional[datetime] = Field(None, description="Schedule publication time")
    organization_id: Optional[int] = Field(None, description="Organization ID (optional)")
    association_type: str = Field("celebration", description="Association type: announcement, celebration, wrap-up")
    use_event_suggestions: bool = Field(True, description="Use event's suggested content and hashtags")

    @validator('association_type')
    def validate_association_type(cls, v):
        valid_types = ['announcement', 'celebration', 'wrap-up', 'auto-draft']
        if v not in valid_types:
            raise ValueError("Association type must be one of: announcement, celebration, wrap-up, auto-draft")
        return v


class UserCalendarPreferencesRequest(BaseModel):
    """DTO for updating user calendar preferences"""
    country_codes: Optional[List[str]] = Field(None, description="Selected countries (ISO codes)")
    event_types: Optional[List[str]] = Field(None, description="Filter by event types")
    auto_create_drafts: Optional[bool] = Field(None, description="Auto-create draft posts for events")
    auto_draft_event_types: Optional[List[str]] = Field(None, description="Event types to auto-draft")
    notification_days_before: Optional[int] = Field(None, ge=0, le=365, description="Days before event to notify")
    enable_notifications: Optional[bool] = Field(None, description="Enable event notifications")


class AutoDraftRequest(BaseModel):
    """DTO for creating auto-draft posts for events"""
    event_ids: Optional[List[int]] = Field(None, description="Specific event IDs (if not provided, uses preferences)")
    event_types: Optional[List[str]] = Field(None, description="Event types to create drafts for")
    start_date: Optional[date] = Field(None, description="Start date for events")
    end_date: Optional[date] = Field(None, description="End date for events")
    days_ahead: int = Field(30, ge=1, le=365, description="Number of days ahead to create drafts")









