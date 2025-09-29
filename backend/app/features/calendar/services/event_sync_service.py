"""
Service for syncing calendar events from external APIs
"""
from typing import List, Dict, Any, Optional
from datetime import date, datetime
import httpx
import logging

from app.features.calendar.models.calendar_event import CalendarEvent, EventType
from app.features.calendar.repository.calendar_repository import CalendarRepository
from app.shared.exceptions import ServiceException
from app.core.config import settings

logger = logging.getLogger(__name__)


class EventSyncService:
    """Service for syncing events from external holiday/event APIs"""
    
    # Calendarific API (free tier: 1000 requests/month)
    CALENDARIFIC_BASE_URL = "https://calendarific.com/api/v2"
    
    def __init__(self):
        self.calendar_repo = CalendarRepository()
        # API key should be in environment variables
        self.api_key = getattr(settings, 'CALENDARIFIC_API_KEY', None) or None
    
    async def fetch_events_from_calendarific(
        self, country_code: str, year: int, country_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch holidays/events from Calendarific API for a specific country and year
        
        Calendarific provides:
        - National holidays (public, federal, bank holidays)
        - Religious holidays (all major religions)
        - Observances (special days, awareness days, etc.)
        - Local/Regional holidays
        
        Args:
            country_code: ISO country code (e.g., 'NP', 'IN', 'US')
            year: Year to fetch events for
            country_name: Optional country name for logging
            
        Returns:
            List of event dictionaries
        """
        if not self.api_key:
            logger.warning("Calendarific API key not configured. Skipping external API fetch.")
            return []
        
        try:
            # Fetch all event types: national, religious, observance, local
            # This includes holidays, festivals, special days, observances
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.CALENDARIFIC_BASE_URL}/holidays",
                    params={
                        "api_key": self.api_key,
                        "country": country_code,
                        "year": year,
                        "type": "national,religious,observance,local"  # Fetch all available types
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json() if response.content else {}
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                    logger.error(f"Calendarific API error for {country_code}: {error_msg}")
                    raise ServiceException(
                        f"Failed to fetch events from Calendarific: {error_msg}",
                        response.status_code
                    )
                
                data = response.json()
                
                if data.get('meta', {}).get('code') != 200:
                    error_msg = data.get('error', {}).get('message', 'Unknown error')
                    raise ServiceException(f"Calendarific API error: {error_msg}", 400)
                
                holidays = data.get('response', {}).get('holidays', [])
                
                # Transform API response to our event format
                events = []
                for holiday in holidays:
                    event_data = self._transform_calendarific_event(holiday, country_code)
                    if event_data:
                        events.append(event_data)
                
                logger.info(f"Fetched {len(events)} events from Calendarific for {country_code} ({year})")
                return events
                
        except httpx.RequestError as e:
            logger.error(f"Network error fetching events from Calendarific: {str(e)}")
            raise ServiceException(f"Failed to fetch events: Network error - {str(e)}", 500)
        except Exception as e:
            logger.error(f"Error fetching events from Calendarific: {str(e)}")
            raise ServiceException(f"Failed to fetch events: {str(e)}", 500)
    
    def _transform_calendarific_event(
        self, holiday: Dict[str, Any], country_code: str
    ) -> Optional[Dict[str, Any]]:
        """
        Transform Calendarific API response to our event format
        
        Calendarific response structure:
        {
            "name": "Holiday Name",
            "description": "Description",
            "date": {
                "iso": "2024-01-01",
                "datetime": {"year": 2024, "month": 1, "day": 1}
            },
            "type": ["national", "religious", "observance"],
            "locations": "All",
            "states": "All"
        }
        """
        try:
            name = holiday.get('name', '')
            if not name:
                return None
            
            # Get date
            date_info = holiday.get('date', {})
            iso_date = date_info.get('iso')
            if not iso_date:
                return None
            
            event_date = datetime.fromisoformat(iso_date).date()
            
            # Determine event type from Calendarific types
            # Calendarific provides: national, religious, observance, local
            types = holiday.get('type', [])
            event_type = EventType.OBSERVANCE  # Default
            
            # Map Calendarific types to our event types
            if 'national' in types:
                # National holidays, public holidays, bank holidays
                event_type = EventType.NATIONAL
            elif 'religious' in types:
                # Religious holidays and festivals
                event_type = EventType.RELIGIOUS
            elif 'observance' in types:
                # Special days, awareness days, observances (like World Health Day, National Coffee Day, etc.)
                event_type = EventType.OBSERVANCE
            elif 'local' in types:
                # Local/regional holidays and festivals
                # Check if it's a festival by name patterns
                name_lower = name.lower()
                if any(word in name_lower for word in ['festival', 'celebration', 'fair', 'carnival']):
                    event_type = EventType.FESTIVAL
                else:
                    event_type = EventType.NATIONAL  # Treat local holidays as national
            else:
                # Check name for festival patterns
                name_lower = name.lower()
                if any(word in name_lower for word in ['festival', 'celebration', 'fair', 'carnival', 'mela']):
                    event_type = EventType.FESTIVAL
                elif any(word in name_lower for word in ['day', 'observance', 'awareness']):
                    event_type = EventType.OBSERVANCE
            
            # Get description
            description = holiday.get('description', '')
            
            # Generate suggested hashtags
            suggested_hashtags = self._generate_hashtags(name, country_code)
            
            # Generate content themes
            suggested_content_themes = self._generate_content_themes(event_type, name)
            
            return {
                'name': name,
                'description': description,
                'event_date': event_date,
                'end_date': None,  # Calendarific doesn't provide end dates
                'country_code': country_code,
                'region': None,  # Can be extracted from states if needed
                'event_type': event_type.value,  # Store as string value
                'is_recurring': True,  # Most holidays are recurring
                'suggested_hashtags': suggested_hashtags,
                'suggested_content_themes': suggested_content_themes,
                'cultural_significance': description,
                'is_custom': False,
                'created_by_user_id': None  # API events have no creator
            }
        except Exception as e:
            logger.error(f"Error transforming Calendarific event: {str(e)}")
            return None
    
    def _generate_hashtags(self, event_name: str, country_code: str) -> List[str]:
        """Generate suggested hashtags for an event"""
        hashtags = []
        
        # Clean event name and create hashtag
        clean_name = event_name.replace(' ', '').replace('-', '')
        hashtags.append(f"#{clean_name}")
        
        # Add country-specific hashtag
        country_hashtags = {
            'NP': ['#Nepal', '#Nepali'],
            'IN': ['#India', '#Indian'],
            'US': ['#USA', '#American'],
            'GB': ['#UK', '#British'],
            'CA': ['#Canada', '#Canadian'],
        }
        if country_code in country_hashtags:
            hashtags.extend(country_hashtags[country_code])
        
        # Add generic holiday hashtags
        hashtags.extend(['#Holiday', '#Celebration', '#Festival'])
        
        return hashtags[:10]  # Limit to 10 hashtags
    
    def _generate_content_themes(self, event_type: EventType, event_name: str) -> List[str]:
        """Generate suggested content themes for an event"""
        themes = []
        
        if event_type == EventType.FESTIVAL:
            themes.extend(['Celebration', 'Joy', 'Community', 'Tradition'])
        elif event_type == EventType.RELIGIOUS:
            themes.extend(['Faith', 'Spirituality', 'Devotion', 'Blessings'])
        elif event_type == EventType.NATIONAL:
            themes.extend(['Patriotism', 'National Pride', 'Unity', 'Heritage'])
        else:
            themes.extend(['Awareness', 'Reflection', 'Community'])
        
        return themes
    
    async def sync_events_for_country(
        self, db, country_code: str, year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Sync events for a country from external API and store in database
        
        This checks if events already exist for the country/year before fetching.
        Events are stored once per country and shared across all users.
        
        Args:
            db: Database session
            country_code: ISO country code
            year: Year to sync (defaults to current year and next year)
            
        Returns:
            Dictionary with sync results
        """
        from sqlalchemy.ext.asyncio import AsyncSession
        from datetime import date
        
        if not year:
            year = date.today().year
        
        # Check if events already exist for this country/year
        existing_events = await self.calendar_repo.get_events_by_date_range(
            db,
            start_date=date(year, 1, 1),
            end_date=date(year, 12, 31),
            country_codes=[country_code]
        )
        
        if existing_events:
            logger.info(f"Events already exist for {country_code} in {year}. Skipping sync.")
            return {
                "synced": False,
                "message": f"Events already exist for {country_code} in {year}",
                "existing_count": len(existing_events),
                "new_count": 0
            }
        
        # Fetch events from API
        try:
            api_events = await self.fetch_events_from_calendarific(country_code, year)
        except ServiceException as e:
            # If API fails, return error but don't crash
            logger.error(f"Failed to fetch events from API: {str(e)}")
            return {
                "synced": False,
                "message": f"Failed to fetch events: {str(e)}",
                "error": str(e),
                "existing_count": 0,
                "new_count": 0
            }
        
        if not api_events:
            return {
                "synced": False,
                "message": f"No events found for {country_code} in {year}",
                "existing_count": 0,
                "new_count": 0
            }
        
        # Store events in database (only if they don't exist)
        new_count = 0
        skipped_count = 0
        
        for event_data in api_events:
            try:
                # Check if event already exists (by name, date, country)
                existing = await self.calendar_repo.find_by_name_and_date(
                    db,
                    event_data['name'],
                    event_data['event_date'],
                    country_code
                )
                
                if existing:
                    skipped_count += 1
                    continue
                
                # Create event
                await self.calendar_repo.create(db, event_data)
                new_count += 1
                
            except Exception as e:
                logger.error(f"Error storing event {event_data.get('name')}: {str(e)}")
                continue
        
        return {
            "synced": True,
            "message": f"Synced {new_count} new events for {country_code} in {year}",
            "existing_count": len(existing_events),
            "new_count": new_count,
            "skipped_count": skipped_count,
            "total_fetched": len(api_events)
        }

