from typing import Optional, List
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.middleware.auth import get_current_user
from app.features.calendar.controller.calendar_controller import CalendarController
from app.features.calendar.services.calendar_service import CalendarService
from app.features.calendar.repository.calendar_repository import CalendarRepository
from app.features.calendar.dto.request import (
    CalendarEventCreateRequest,
    CalendarEventUpdateRequest,
    CalendarEventListRequest,
    CalendarEventCreatePostRequest,
    UserCalendarPreferencesRequest,
    AutoDraftRequest,
)
from app.features.posts.repository.post_repository import PostRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.posts.services.post_service import PostService
from app.shared.media import get_media_service

router = APIRouter(prefix="/calendar", tags=["calendar"])


def get_calendar_controller(db: AsyncSession = Depends(get_async_db)) -> CalendarController:
    """Dependency to get calendar controller with all dependencies"""
    # Initialize post service dependencies
    post_repository = PostRepository(db)
    social_account_repository = SocialAccountRepository(db)
    facebook_page_repository = FacebookPageRepository(db)
    facebook_page_service = FacebookPageService(facebook_page_repository, social_account_repository)
    media_service = get_media_service()
    post_service = PostService(post_repository, social_account_repository, facebook_page_service, media_service)
    
    # Initialize calendar repository and service
    calendar_repository = CalendarRepository()
    calendar_service = CalendarService(
        calendar_repository=calendar_repository,
        post_service=post_service
    )
    
    return CalendarController(calendar_service)


@router.post("/events", response_model=dict)
async def create_event(
    event_data: CalendarEventCreateRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Create a new calendar event (custom event)"""
    return await controller.create_event(db, event_data, current_user.id)


@router.get("/events/{event_id}", response_model=dict)
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Get calendar event by ID"""
    return await controller.get_event(db, event_id)


@router.put("/events/{event_id}", response_model=dict)
async def update_event(
    event_id: int,
    event_data: CalendarEventUpdateRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Update calendar event (only custom events)"""
    return await controller.update_event(db, event_id, event_data, current_user.id)


@router.delete("/events/{event_id}", response_model=dict)
async def delete_event(
    event_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Delete calendar event (only custom events)"""
    return await controller.delete_event(db, event_id, current_user.id)


@router.get("/events", response_model=dict)
async def list_events(
    start_date: Optional[date] = Query(None, description="Start date for filtering events"),
    end_date: Optional[date] = Query(None, description="End date for filtering events"),
    country_codes: Optional[str] = Query(None, description="Comma-separated country codes"),
    region: Optional[str] = Query(None, description="Filter by region"),
    event_types: Optional[str] = Query(None, description="Comma-separated event types"),
    search: Optional[str] = Query(None, description="Search in event name/description"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("event_date", description="Sort field"),
    sort_order: str = Query("asc", description="Sort order (asc/desc)"),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Get list of calendar events with filters, search, sort, and pagination"""
    # Parse comma-separated values
    country_codes_list = [c.strip() for c in country_codes.split(",")] if country_codes else None
    event_types_list = [e.strip() for e in event_types.split(",")] if event_types else None
    
    list_request = CalendarEventListRequest(
        start_date=start_date,
        end_date=end_date,
        country_codes=country_codes_list,
        region=region,
        event_types=event_types_list,
        search=search,
        page=page,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    return await controller.list_events(db, list_request)


@router.post("/events/{event_id}/create-post", response_model=dict)
async def create_post_from_event(
    event_id: int,
    request: CalendarEventCreatePostRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Create a post from a calendar event"""
    # Set event_id from path
    request.event_id = event_id
    return await controller.create_post_from_event(db, request, current_user.id)


@router.post("/auto-draft", response_model=dict)
async def create_auto_drafts(
    request: AutoDraftRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Create automatic draft posts for events based on user preferences"""
    return await controller.create_auto_drafts(db, current_user.id, request)


@router.get("/preferences", response_model=dict)
async def get_user_preferences(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Get user calendar preferences"""
    return await controller.get_user_preferences(db, current_user.id)


@router.put("/preferences", response_model=dict)
async def update_user_preferences(
    preferences_data: UserCalendarPreferencesRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """Update user calendar preferences"""
    return await controller.update_user_preferences(db, current_user.id, preferences_data)


@router.post("/sync/{country_code}", response_model=dict)
async def sync_country_events(
    country_code: str,
    year: Optional[int] = Query(None, description="Year to sync (defaults to current year)"),
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: CalendarController = Depends(get_calendar_controller)
):
    """
    Sync events for a country from external API (Calendarific)
    
    Events are stored once per country and shared across all users.
    This endpoint checks if events already exist before fetching from API.
    """
    return await controller.sync_country_events(db, country_code.upper(), year)

