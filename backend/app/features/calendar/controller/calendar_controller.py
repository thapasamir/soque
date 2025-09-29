from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.calendar.services.calendar_service import CalendarService
from app.shared.response import ServerResponse
from app.features.calendar.dto.request import (
    CalendarEventCreateRequest,
    CalendarEventUpdateRequest,
    CalendarEventListRequest,
    CalendarEventCreatePostRequest,
    UserCalendarPreferencesRequest,
    AutoDraftRequest,
)


class CalendarController:
    """Controller for calendar event management"""
    
    def __init__(self, calendar_service: CalendarService):
        self.service = calendar_service

    async def create_event(
        self, db: AsyncSession, event_data: CalendarEventCreateRequest, user_id: int
    ) -> Dict[str, Any]:
        """Create a new calendar event"""
        result = await self.service.create_event(db, event_data, user_id)
        return ServerResponse.success(result, "Calendar event created successfully").to_dict()

    async def get_event(self, db: AsyncSession, event_id: int) -> Dict[str, Any]:
        """Get calendar event by ID"""
        result = await self.service.get_event_by_id(db, event_id)
        return ServerResponse.success(result, "Calendar event retrieved successfully").to_dict()

    async def update_event(
        self, db: AsyncSession, event_id: int, event_data: CalendarEventUpdateRequest, user_id: int
    ) -> Dict[str, Any]:
        """Update calendar event"""
        result = await self.service.update_event(db, event_id, event_data, user_id)
        return ServerResponse.success(result, "Calendar event updated successfully").to_dict()

    async def delete_event(
        self, db: AsyncSession, event_id: int, user_id: int
    ) -> Dict[str, Any]:
        """Delete calendar event"""
        await self.service.delete_event(db, event_id, user_id)
        return ServerResponse.success(None, "Calendar event deleted successfully").to_dict()

    async def list_events(
        self, db: AsyncSession, list_request: CalendarEventListRequest
    ) -> Dict[str, Any]:
        """Get list of calendar events"""
        result = await self.service.list_events(db, list_request)
        return ServerResponse.success(result, "Calendar events retrieved successfully").to_dict()

    async def create_post_from_event(
        self, db: AsyncSession, request: CalendarEventCreatePostRequest, user_id: int
    ) -> Dict[str, Any]:
        """Create a post from a calendar event"""
        result = await self.service.create_post_from_event(db, request, user_id)
        return ServerResponse.success(result, "Post created from event successfully").to_dict()

    async def create_auto_drafts(
        self, db: AsyncSession, user_id: int, request: AutoDraftRequest
    ) -> Dict[str, Any]:
        """Create automatic draft posts for events"""
        result = await self.service.create_auto_drafts(db, user_id, request)
        return ServerResponse.success(result, result.message).to_dict()

    async def get_user_preferences(
        self, db: AsyncSession, user_id: int
    ) -> Dict[str, Any]:
        """Get user calendar preferences"""
        result = await self.service.get_user_preferences(db, user_id)
        return ServerResponse.success(result, "User preferences retrieved successfully").to_dict()

    async def update_user_preferences(
        self, db: AsyncSession, user_id: int, preferences_data: UserCalendarPreferencesRequest
    ) -> Dict[str, Any]:
        """Update user calendar preferences"""
        result = await self.service.update_user_preferences(db, user_id, preferences_data)
        return ServerResponse.success(result, "User preferences updated successfully").to_dict()

    async def sync_country_events(
        self, db: AsyncSession, country_code: str, year: Optional[int] = None
    ) -> Dict[str, Any]:
        """Sync events for a country from external API"""
        result = await self.service.sync_country_events(db, country_code, year)
        return ServerResponse.success(result, result.get("message", "Events synced successfully")).to_dict()
