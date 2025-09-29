from typing import Optional, List
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc, asc
from sqlalchemy.orm import selectinload
import logging

from app.features.calendar.models.calendar_event import (
    CalendarEvent, EventType, EventPostAssociation, UserCalendarPreferences
)
from app.features.calendar.dto.request import CalendarEventListRequest

logger = logging.getLogger(__name__)


class CalendarRepository:
    """
    Repository for Calendar database operations.
    
    Note: This repository does NOT handle transactions (commit/rollback).
    Transaction management should be handled at the service layer.
    All methods accept a database session as a parameter for consistency.
    """

    async def find_by_id(self, db: AsyncSession, event_id: int) -> Optional[CalendarEvent]:
        """Find calendar event by ID"""
        result = await db.execute(
            select(CalendarEvent)
            .where(CalendarEvent.id == event_id)
        )
        return result.scalar_one_or_none()

    async def find_by_name_and_date(
        self, db: AsyncSession, name: str, event_date: date, country_code: Optional[str] = None
    ) -> Optional[CalendarEvent]:
        """Find calendar event by name, date, and optionally country"""
        query = select(CalendarEvent).where(
            and_(
                CalendarEvent.name == name,
                CalendarEvent.event_date == event_date
            )
        )
        if country_code:
            query = query.where(CalendarEvent.country_code == country_code)
        
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, event_data: dict) -> CalendarEvent:
        """Create new calendar event (pure data operation)"""
        db_event = CalendarEvent(**event_data)
        db.add(db_event)
        await db.flush()
        await db.refresh(db_event)
        return db_event

    async def update(self, db: AsyncSession, event: CalendarEvent, update_data: dict) -> CalendarEvent:
        """Update calendar event (pure data operation)"""
        for field, value in update_data.items():
            setattr(event, field, value)
        
        db.add(event)
        await db.flush()
        await db.refresh(event)
        return event

    async def delete(self, db: AsyncSession, event: CalendarEvent) -> None:
        """Delete calendar event"""
        await db.delete(event)
        await db.flush()

    async def list_events(
        self, db: AsyncSession, list_request: CalendarEventListRequest
    ) -> tuple[List[CalendarEvent], int]:
        """Get list of calendar events with filters, search, sort, and pagination"""
        # Build base query
        query = select(CalendarEvent)
        count_query = select(func.count(CalendarEvent.id))
        
        conditions = []
        
        # Date filters
        if list_request.start_date:
            conditions.append(CalendarEvent.event_date >= list_request.start_date)
        if list_request.end_date:
            conditions.append(
                or_(
                    CalendarEvent.event_date <= list_request.end_date,
                    and_(
                        CalendarEvent.end_date.isnot(None),
                        CalendarEvent.end_date <= list_request.end_date
                    )
                )
            )
        
        # Country filter
        if list_request.country_codes:
            conditions.append(CalendarEvent.country_code.in_(list_request.country_codes))
        
        # Region filter
        if list_request.region:
            conditions.append(CalendarEvent.region == list_request.region)
        
        # Event type filter
        if list_request.event_types:
            # Filter by string values (event_type is stored as string)
            valid_types = [et for et in list_request.event_types if et in [e.value for e in EventType]]
            if valid_types:
                conditions.append(CalendarEvent.event_type.in_(valid_types))
        
        # Search
        if list_request.search:
            search_term = f"%{list_request.search}%"
            conditions.append(
                or_(
                    CalendarEvent.name.ilike(search_term),
                    CalendarEvent.description.ilike(search_term)
                )
            )
        
        # Apply conditions to both queries
        if conditions:
            query = query.where(and_(*conditions))
            count_query = count_query.where(and_(*conditions))
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Sorting
        sort_column = getattr(CalendarEvent, list_request.sort_by, CalendarEvent.event_date)
        if list_request.sort_order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
        
        # Pagination
        query = query.offset(list_request.offset).limit(list_request.limit)
        
        # Execute query
        result = await db.execute(query)
        events = result.scalars().all()
        
        return list(events), total

    async def get_events_by_date_range(
        self, db: AsyncSession, start_date: date, end_date: date, country_codes: Optional[List[str]] = None
    ) -> List[CalendarEvent]:
        """Get events within a date range"""
        conditions = [
            CalendarEvent.event_date >= start_date,
            or_(
                CalendarEvent.event_date <= end_date,
                and_(
                    CalendarEvent.end_date.isnot(None),
                    CalendarEvent.end_date <= end_date
                )
            )
        ]
        
        if country_codes:
            conditions.append(CalendarEvent.country_code.in_(country_codes))
        
        query = select(CalendarEvent).where(and_(*conditions)).order_by(CalendarEvent.event_date)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_upcoming_events(
        self, db: AsyncSession, days_ahead: int = 30, country_codes: Optional[List[str]] = None
    ) -> List[CalendarEvent]:
        """Get upcoming events within specified days"""
        from datetime import timedelta
        today = date.today()
        end_date = today + timedelta(days=days_ahead)
        
        conditions = [
            CalendarEvent.event_date >= today,
            CalendarEvent.event_date <= end_date
        ]
        
        if country_codes:
            conditions.append(CalendarEvent.country_code.in_(country_codes))
        
        query = select(CalendarEvent).where(and_(*conditions)).order_by(CalendarEvent.event_date)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_event_post_count(self, db: AsyncSession, event_id: int) -> int:
        """Get count of posts associated with an event"""
        result = await db.execute(
            select(func.count(EventPostAssociation.id))
            .where(EventPostAssociation.event_id == event_id)
        )
        return result.scalar() or 0

    async def create_event_post_association(
        self, db: AsyncSession, event_id: int, post_id: int, association_type: Optional[str] = None
    ) -> EventPostAssociation:
        """Create association between event and post"""
        association = EventPostAssociation(
            event_id=event_id,
            post_id=post_id,
            association_type=association_type
        )
        db.add(association)
        await db.flush()
        await db.refresh(association)
        return association

    async def get_user_preferences(self, db: AsyncSession, user_id: int) -> Optional[UserCalendarPreferences]:
        """Get user calendar preferences"""
        result = await db.execute(
            select(UserCalendarPreferences)
            .where(UserCalendarPreferences.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_user_preferences(
        self, db: AsyncSession, user_id: int, preferences_data: dict
    ) -> UserCalendarPreferences:
        """Create user calendar preferences"""
        preferences = UserCalendarPreferences(user_id=user_id, **preferences_data)
        db.add(preferences)
        await db.flush()
        await db.refresh(preferences)
        return preferences

    async def update_user_preferences(
        self, db: AsyncSession, preferences: UserCalendarPreferences, update_data: dict
    ) -> UserCalendarPreferences:
        """Update user calendar preferences"""
        from sqlalchemy.orm.attributes import flag_modified
        
        logger.info(f"Updating preferences {preferences.id} with fields: {list(update_data.keys())}")
        
        for field, value in update_data.items():
            logger.debug(f"Setting {field} = {value} (type: {type(value)})")
            setattr(preferences, field, value)
            # Explicitly mark array fields as modified so SQLAlchemy detects the change
            if field in ['country_codes', 'event_types', 'auto_draft_event_types']:
                flag_modified(preferences, field)
        
        db.add(preferences)
        await db.flush()
        await db.refresh(preferences)
        
        # Log the updated values to verify
        logger.info(f"Preferences updated. country_codes: {preferences.country_codes}, event_types: {preferences.event_types}")
        
        return preferences

    async def get_events_for_auto_draft(
        self, db: AsyncSession, user_id: int, days_ahead: int, event_types: Optional[List[str]] = None
    ) -> List[CalendarEvent]:
        """Get events that should have auto-draft posts created"""
        from datetime import timedelta
        today = date.today()
        end_date = today + timedelta(days=days_ahead)
        
        # Get user preferences
        preferences = await self.get_user_preferences(db, user_id)
        
        conditions = [
            CalendarEvent.event_date >= today,
            CalendarEvent.event_date <= end_date
        ]
        
        # Filter by user's country preferences
        if preferences and preferences.country_codes:
            conditions.append(CalendarEvent.country_code.in_(preferences.country_codes))
        
        # Filter by event types
        if event_types:
            valid_types = [et for et in event_types if et in [e.value for e in EventType]]
            if valid_types:
                conditions.append(CalendarEvent.event_type.in_(valid_types))
        elif preferences and preferences.auto_draft_event_types:
            valid_types = [et for et in preferences.auto_draft_event_types if et in [e.value for e in EventType]]
            if valid_types:
                conditions.append(CalendarEvent.event_type.in_(valid_types))
        
        # Exclude events that already have auto-draft posts
        subquery = select(EventPostAssociation.event_id).where(
            EventPostAssociation.association_type == "auto-draft"
        )
        conditions.append(~CalendarEvent.id.in_(subquery))
        
        query = select(CalendarEvent).where(and_(*conditions)).order_by(CalendarEvent.event_date)
        result = await db.execute(query)
        return result.scalars().all()

