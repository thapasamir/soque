from typing import List, Dict, Any, Optional
from datetime import date, datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.features.calendar.repository.calendar_repository import CalendarRepository
from app.features.calendar.models.calendar_event import CalendarEvent, EventType, UserCalendarPreferences
from app.features.calendar.services.event_sync_service import EventSyncService
from app.features.calendar.dto.request import (
    CalendarEventCreateRequest,
    CalendarEventUpdateRequest,
    CalendarEventListRequest,
    CalendarEventCreatePostRequest,
    UserCalendarPreferencesRequest,
    AutoDraftRequest,
)
from app.features.calendar.dto.response import (
    CalendarEventResponse,
    CalendarEventListResponse,
    UserCalendarPreferencesResponse,
    AutoDraftResultResponse,
)
from app.features.posts.services.post_service import PostService
from app.features.posts.dto.request import CreatePostRequest
from app.features.posts.models.post import PostStatus
from app.shared.pagination import create_paginated_response
from app.shared.exceptions import ServiceException
from app.core.transaction import transaction

logger = logging.getLogger(__name__)


class CalendarService:
    """Service for calendar event management and post creation"""
    
    def __init__(
        self, 
        calendar_repository: CalendarRepository,
        post_service: Optional[PostService] = None,
        event_sync_service: Optional[EventSyncService] = None
    ):
        self.calendar_repo = calendar_repository
        self.post_service = post_service
        self.event_sync_service = event_sync_service or EventSyncService()

    def _to_event_response(self, event: CalendarEvent, post_count: int = 0) -> CalendarEventResponse:
        """Convert calendar event model to response DTO"""
        return CalendarEventResponse(
            id=event.id,
            name=event.name,
            description=event.description,
            event_date=event.event_date,
            end_date=event.end_date,
            country_code=event.country_code,
            region=event.region,
            event_type=event.event_type,  # Already a string
            is_recurring=event.is_recurring,
            suggested_hashtags=event.suggested_hashtags or [],
            suggested_content_themes=event.suggested_content_themes or [],
            cultural_significance=event.cultural_significance,
            is_custom=event.is_custom,
            user_id=event.created_by_user_id,  # Changed from user_id to created_by_user_id
            created_at=event.created_at,
            updated_at=event.updated_at,
            post_count=post_count
        )

    async def create_event(
        self, db: AsyncSession, event_data: CalendarEventCreateRequest, user_id: Optional[int] = None
    ) -> CalendarEventResponse:
        """Create a new calendar event"""
        async with transaction(db):
            # Check for duplicate event
            existing = await self.calendar_repo.find_by_name_and_date(
                db, event_data.name, event_data.event_date, event_data.country_code
            )
            if existing:
                raise ServiceException(
                    f"Event '{event_data.name}' already exists for {event_data.event_date}",
                    409
                )

            # Validate event type (stored as string, not enum)
            EventType(event_data.event_type)  # Validate it's a valid enum value
            
            # Prepare event data (store as string)
            event_dict = event_data.dict()
            # event_type is already a string in the dict, no conversion needed
            
            # Set source information: custom events have created_by_user_id, API events don't
            if user_id is not None:
                event_dict['is_custom'] = True
                event_dict['created_by_user_id'] = user_id
            else:
                event_dict['is_custom'] = False
                event_dict['created_by_user_id'] = None  # API events have no creator

            # Create event
            event = await self.calendar_repo.create(db, event_dict)
            
            post_count = await self.calendar_repo.get_event_post_count(db, event.id)
            return self._to_event_response(event, post_count)

    async def get_event_by_id(self, db: AsyncSession, event_id: int) -> CalendarEventResponse:
        """Get calendar event by ID"""
        event = await self.calendar_repo.find_by_id(db, event_id)
        if not event:
            raise ServiceException("Calendar event not found", 404)
        
        post_count = await self.calendar_repo.get_event_post_count(db, event_id)
        return self._to_event_response(event, post_count)

    async def update_event(
        self, db: AsyncSession, event_id: int, event_data: CalendarEventUpdateRequest, user_id: Optional[int] = None
    ) -> CalendarEventResponse:
        """Update calendar event"""
        async with transaction(db):
            event = await self.calendar_repo.find_by_id(db, event_id)
            if not event:
                raise ServiceException("Calendar event not found", 404)
            
            # Check if user can update (only custom events can be updated by creator)
            if not event.is_custom:
                raise ServiceException("Only custom events can be updated", 403)
            
            if user_id and event.created_by_user_id != user_id:
                raise ServiceException("You can only update your own custom events", 403)

            # Prepare update data (event_type stored as string)
            update_dict = event_data.dict(exclude_unset=True)
            
            # Validate event type if provided
            if event_data.event_type:
                EventType(event_data.event_type)  # Validate it's a valid enum value
                # event_type is already a string in the dict

            # Update event
            updated_event = await self.calendar_repo.update(db, event, update_dict)
            
            post_count = await self.calendar_repo.get_event_post_count(db, event_id)
            return self._to_event_response(updated_event, post_count)

    async def delete_event(self, db: AsyncSession, event_id: int, user_id: Optional[int] = None) -> None:
        """Delete calendar event (only custom events can be deleted)"""
        async with transaction(db):
            event = await self.calendar_repo.find_by_id(db, event_id)
            if not event:
                raise ServiceException("Calendar event not found", 404)
            
            if not event.is_custom:
                raise ServiceException("Only custom events can be deleted", 403)
            
            if user_id and event.created_by_user_id != user_id:
                raise ServiceException("You can only delete your own custom events", 403)

            await self.calendar_repo.delete(db, event)

    async def list_events(
        self, db: AsyncSession, list_request: CalendarEventListRequest
    ) -> CalendarEventListResponse:
        """Get list of calendar events with filters, search, sort, and pagination"""
        events, total = await self.calendar_repo.list_events(db, list_request)
        
        # Get post counts for each event
        event_responses = []
        for event in events:
            post_count = await self.calendar_repo.get_event_post_count(db, event.id)
            event_responses.append(self._to_event_response(event, post_count))
        
        total_pages = (total + list_request.limit - 1) // list_request.limit
        
        return CalendarEventListResponse(
            events=event_responses,
            total=total,
            page=list_request.page,
            limit=list_request.limit,
            total_pages=total_pages
        )

    async def create_post_from_event(
        self, db: AsyncSession, request: CalendarEventCreatePostRequest, user_id: int
    ) -> Dict[str, Any]:
        """Create a post from a calendar event"""
        async with transaction(db):
            # Get event
            event = await self.calendar_repo.find_by_id(db, request.event_id)
            if not event:
                raise ServiceException("Calendar event not found", 404)

            # Prepare post data
            title = request.title
            content = request.content
            hashtags = request.hashtags or []
            scheduled_at = request.scheduled_at

            # Use event suggestions if requested
            if request.use_event_suggestions:
                if not title:
                    # Generate title from event
                    title = f"Celebrating {event.name}"
                    if event.event_date:
                        title += f" {event.event_date.year}"
                
                if not content:
                    # Generate content from event
                    content = f"Join us in celebrating {event.name}!"
                    if event.description:
                        content += f"\n\n{event.description}"
                    if event.cultural_significance:
                        content += f"\n\n{event.cultural_significance}"
                
                # Add suggested hashtags
                if event.suggested_hashtags:
                    hashtags.extend([h for h in event.suggested_hashtags if h not in hashtags])
            
            # Set default scheduled time to event date at 9 AM if not provided
            if not scheduled_at and event.event_date:
                scheduled_at = datetime.combine(event.event_date, datetime.min.time().replace(hour=9))

            # Create post request
            post_request = CreatePostRequest(
                title=title or f"Post for {event.name}",
                content=content or f"Content for {event.name}",
                caption=request.caption,
                hashtags=hashtags,
                platforms=request.platforms,
                scheduled_at=scheduled_at,
                organization_id=request.organization_id
            )

            # Create post using post service
            if not self.post_service:
                raise ServiceException("Post service not available", 500)
            post_response = await self.post_service.create_post(user_id, post_request)

            # Create event-post association
            await self.calendar_repo.create_event_post_association(
                db,
                event_id=request.event_id,
                post_id=post_response.id,
                association_type=request.association_type
            )

            return {
                "post": post_response,
                "event": self._to_event_response(event)
            }

    async def create_auto_drafts(
        self, db: AsyncSession, user_id: int, request: AutoDraftRequest
    ) -> AutoDraftResultResponse:
        """Create automatic draft posts for events based on user preferences"""
        async with transaction(db):
            # Get events for auto-draft
            if request.event_ids:
                # Specific events requested
                events = []
                for event_id in request.event_ids:
                    event = await self.calendar_repo.find_by_id(db, event_id)
                    if event:
                        events.append(event)
            else:
                # Get events based on preferences and filters
                days_ahead = request.days_ahead
                event_types = request.event_types
                
                if request.start_date and request.end_date:
                    events = await self.calendar_repo.get_events_by_date_range(
                        db, request.start_date, request.end_date
                    )
                    # Filter by event types if specified
                    if event_types:
                        valid_types = [et for et in event_types if et in [e.value for e in EventType]]
                        events = [e for e in events if e.event_type in valid_types]
                else:
                    events = await self.calendar_repo.get_events_for_auto_draft(
                        db, user_id, days_ahead, event_types
                    )

            created_count = 0
            created_event_ids = []

            for event in events:
                try:
                    # Check if auto-draft already exists
                    existing_associations = await self.calendar_repo.get_event_post_count(db, event.id)
                    # For simplicity, we'll create a draft even if posts exist (user can delete duplicates)
                    
                    # Generate post content
                    title = f"Celebrating {event.name}"
                    if event.event_date:
                        title += f" {event.event_date.year}"
                    
                    content = f"Join us in celebrating {event.name}!"
                    if event.description:
                        content += f"\n\n{event.description}"
                    if event.cultural_significance:
                        content += f"\n\n{event.cultural_significance}"

                    # Create draft post
                    post_request = CreatePostRequest(
                        title=title,
                        content=content,
                        caption=None,
                        hashtags=event.suggested_hashtags or [],
                        platforms=None,  # User can add platforms later
                        scheduled_at=None,  # Draft, not scheduled
                        organization_id=None
                    )

                    if not self.post_service:
                        raise ServiceException("Post service not available", 500)
                    post_response = await self.post_service.create_post(user_id, post_request)

                    # Create association
                    await self.calendar_repo.create_event_post_association(
                        db,
                        event_id=event.id,
                        post_id=post_response.id,
                        association_type="auto-draft"
                    )

                    created_count += 1
                    created_event_ids.append(event.id)
                except Exception as e:
                    # Log error but continue with other events
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.error(f"Failed to create auto-draft for event {event.id}: {str(e)}")
                    continue

            return AutoDraftResultResponse(
                created_count=created_count,
                event_ids=created_event_ids,
                message=f"Created {created_count} draft post(s) for events"
            )

    async def get_user_preferences(self, db: AsyncSession, user_id: int) -> UserCalendarPreferencesResponse:
        """Get user calendar preferences"""
        preferences = await self.calendar_repo.get_user_preferences(db, user_id)
        
        if not preferences:
            # Create default preferences
            preferences = await self.calendar_repo.create_user_preferences(
                db, user_id, {
                    "country_codes": [],
                    "event_types": [],
                    "auto_create_drafts": False,
                    "auto_draft_event_types": [],
                    "notification_days_before": 7,
                    "enable_notifications": True
                }
            )
        
        return UserCalendarPreferencesResponse(
            id=preferences.id,
            user_id=preferences.user_id,
            country_codes=preferences.country_codes or [],
            event_types=preferences.event_types or [],
            auto_create_drafts=preferences.auto_create_drafts,
            auto_draft_event_types=preferences.auto_draft_event_types or [],
            notification_days_before=preferences.notification_days_before,
            enable_notifications=preferences.enable_notifications,
            created_at=preferences.created_at,
            updated_at=preferences.updated_at
        )

    async def update_user_preferences(
        self, db: AsyncSession, user_id: int, preferences_data: UserCalendarPreferencesRequest
    ) -> UserCalendarPreferencesResponse:
        """Update user calendar preferences"""
        async with transaction(db):
            preferences = await self.calendar_repo.get_user_preferences(db, user_id)
            
            # Get all provided fields from the request
            # Use exclude_unset=False to include all fields (even if they're empty arrays)
            # This ensures that explicitly set empty arrays are saved
            update_dict = preferences_data.dict(exclude_unset=False)
            # Remove None values but keep empty lists, False, and 0
            update_dict = {k: v for k, v in update_dict.items() if v is not None}
            
            # Log the update dict for debugging
            logger.info(f"Updating preferences for user {user_id} with data: {update_dict}")
            logger.info(f"Update dict keys: {list(update_dict.keys())}")
            
            if not preferences:
                # Create new preferences with defaults for missing fields
                if 'country_codes' not in update_dict:
                    update_dict['country_codes'] = []
                if 'event_types' not in update_dict:
                    update_dict['event_types'] = []
                if 'auto_draft_event_types' not in update_dict:
                    update_dict['auto_draft_event_types'] = []
                if 'auto_create_drafts' not in update_dict:
                    update_dict['auto_create_drafts'] = False
                if 'notification_days_before' not in update_dict:
                    update_dict['notification_days_before'] = 7
                if 'enable_notifications' not in update_dict:
                    update_dict['enable_notifications'] = True
                preferences = await self.calendar_repo.create_user_preferences(db, user_id, update_dict)
            else:
                # Update existing preferences - update only provided fields
                preferences = await self.calendar_repo.update_user_preferences(db, preferences, update_dict)
            
            return UserCalendarPreferencesResponse(
                id=preferences.id,
                user_id=preferences.user_id,
                country_codes=preferences.country_codes or [],
                event_types=preferences.event_types or [],
                auto_create_drafts=preferences.auto_create_drafts,
                auto_draft_event_types=preferences.auto_draft_event_types or [],
                notification_days_before=preferences.notification_days_before,
                enable_notifications=preferences.enable_notifications,
                created_at=preferences.created_at,
                updated_at=preferences.updated_at
            )

    async def sync_country_events(
        self, db: AsyncSession, country_code: str, year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Sync events for a country from external API
        
        This fetches events from Calendarific API and stores them in the database.
        Events are stored once per country and shared across all users.
        """
        return await self.event_sync_service.sync_events_for_country(db, country_code, year)

