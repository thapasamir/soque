"""
Response DTOs for calendar feature
"""
from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field


class CalendarEventResponse(BaseModel):
    """DTO for calendar event response"""
    id: int
    name: str
    description: Optional[str] = None
    event_date: date
    end_date: Optional[date] = None
    country_code: Optional[str] = None
    region: Optional[str] = None
    event_type: str
    is_recurring: bool
    suggested_hashtags: List[str] = []
    suggested_content_themes: List[str] = []
    cultural_significance: Optional[str] = None
    is_custom: bool
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    post_count: int = Field(0, description="Number of posts associated with this event")

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }


class EventPostAssociationResponse(BaseModel):
    """DTO for event-post association response"""
    id: int
    event_id: int
    post_id: int
    association_type: Optional[str] = None
    created_at: datetime
    event: Optional[CalendarEventResponse] = None

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CalendarEventListResponse(BaseModel):
    """DTO for paginated calendar events list"""
    events: List[CalendarEventResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class UserCalendarPreferencesResponse(BaseModel):
    """DTO for user calendar preferences response"""
    id: int
    user_id: int
    country_codes: List[str]
    event_types: List[str] = []
    auto_create_drafts: bool
    auto_draft_event_types: List[str] = []
    notification_days_before: int
    enable_notifications: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AutoDraftResultResponse(BaseModel):
    """DTO for auto-draft creation result"""
    created_count: int
    event_ids: List[int]
    message: str









