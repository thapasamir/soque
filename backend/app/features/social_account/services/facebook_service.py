from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import httpx

from app.features.social_account.models.social_account import SocialPlatform, SocialAccountStatus
from app.features.social_account.dto.metadata import (
    SocialAccountMetadata,
    ProfileInfo,
    Statistics,
    BusinessInfo,
    PlatformSpecific
)
from app.shared.exceptions import ServiceException
from app.core.config import settings


class FacebookService:
    """Service for Facebook-specific operations"""
    
    BASE_URL = "https://graph.facebook.com/v23.0"
    
    async def verify_access_token(self, access_token: str) -> Dict[str, Any]:
        """Verify Facebook access token and get comprehensive user info"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/me",
                    params={
                        "fields": "id,name,picture.type(large),link,email,verified,about,website,location,cover",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Invalid Facebook access token: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to verify Facebook token: {str(e)}", 500)
    
    async def get_page_info(self, access_token: str, page_id: str) -> Dict[str, Any]:
        """Get comprehensive Facebook page information"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{page_id}",
                    params={
                        "fields": "id,name,username,followers_count,picture.type(large),cover,about,website,location,category,verification_status,link,phone,emails,hours,fan_count,talking_about_count,checkins,description,mission,products,awards,bio,birthday,company_overview,founded,general_info,impressum,payment_options,parking,public_transit,restaurant_services,restaurant_specialties,price_range,hours,category_list,overall_star_rating,rating_count,single_line_address,store_location_descriptor",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Failed to get Facebook page info: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to get Facebook page info: {str(e)}", 500)
    
    async def get_user_pages(self, access_token: str) -> Dict[str, Any]:
        """Get user's Facebook pages with comprehensive information"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/me/accounts",
                    params={
                        "fields": "id,name,access_token,category,picture.type(large),fan_count,talking_about_count,link,about,website,location,verification_status,cover",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Failed to get Facebook pages: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to get Facebook pages: {str(e)}", 500)
    
    async def get_comprehensive_page_data(self, user_access_token: str, page_id: str) -> Dict[str, Any]:
        """Get comprehensive page data including all metadata"""
        try:
            # First get user's pages to find the page access token
            pages_response = await self.get_user_pages(user_access_token)
            
            page_access_token = None
            page_basic_info = None
            
            for page in pages_response.get('data', []):
                if page['id'] == page_id:
                    page_access_token = page.get('access_token')
                    page_basic_info = page
                    break
            
            if not page_access_token:
                raise ServiceException(f"Page {page_id} not found or no access token available", 404)
            
            # Get detailed page information using the page access token
            detailed_page_info = await self.get_page_info(page_access_token, page_id)
            
            # Merge basic and detailed info
            comprehensive_data = {**page_basic_info, **detailed_page_info}
            comprehensive_data['page_access_token'] = page_access_token
            
            return comprehensive_data
            
        except ServiceException:
            raise
        except Exception as e:
            raise ServiceException(f"Failed to get comprehensive page data: {str(e)}", 500)
    
    def prepare_account_data(
        self, 
        user_id: int, 
        token_data: Dict[str, Any], 
        user_info: Dict[str, Any],
        scopes: Optional[str] = None
    ) -> Dict[str, Any]:
        """Prepare account data for database storage with structured Facebook metadata"""
        # Calculate token expiration
        expires_at = None
        if token_data.get('expires_in'):
            expires_at = datetime.utcnow() + timedelta(seconds=int(token_data['expires_in']))
        
        # Create simplified metadata
        profile_info = ProfileInfo(
            profile_picture_url=user_info.get('picture', {}).get('data', {}).get('url'),
            verified=user_info.get('verified', False),
            external_url=user_info.get('link')
        )
        
        statistics = Statistics(
            follower_count=user_info.get('followers_count'),
            fan_count=user_info.get('fan_count')
        )
        
        business_info = BusinessInfo(
            category=user_info.get('category')
        )
        
        platform_specific = PlatformSpecific(
            platform_id=user_info['id'],
            username=user_info.get('username')
        )
        
        metadata = SocialAccountMetadata(
            profile_info=profile_info,
            statistics=statistics,
            business_info=business_info,
            platform_specific=platform_specific,
            last_updated=datetime.utcnow().isoformat(),
            data_source='facebook_graph_api'
        )
        
        return {
            'user_id': user_id,
            'platform': SocialPlatform.FACEBOOK,
            'platform_user_id': user_info['id'],
            'username': user_info.get('username') or user_info.get('name', ''),
            'display_name': user_info.get('name', ''),
            'access_token': token_data['access_token'],
            'refresh_token': token_data.get('refresh_token'),
            'token_expires_at': expires_at,
            'status': SocialAccountStatus.ACTIVE,
            'account_metadata': metadata.model_dump()  # Convert to dict for JSON storage
        }
    
    async def refresh_token(self, access_token: str) -> Dict[str, Any]:
        """Exchange Facebook short-lived access token for long-lived token"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/oauth/access_token",
                    params={
                        "grant_type": "fb_exchange_token",
                        "client_id": settings.FACEBOOK_APP_ID,
                        "client_secret": settings.FACEBOOK_APP_SECRET,
                        "fb_exchange_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json() if response.content else {}
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                    raise ServiceException(f"Failed to refresh Facebook token: {error_msg}", 400)
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to refresh Facebook token: {str(e)}", 500)
    
    async def update_account_metadata(self, access_token: str, platform_user_id: str) -> Dict[str, Any]:
        """Update metadata for an existing Facebook account using structured DTOs"""
        try:
            # Get fresh user/page info
            user_info = await self.verify_access_token(access_token)
            
            # If this is a page, get additional page info
            if platform_user_id != user_info.get('id'):
                page_info = await self.get_page_info(access_token, platform_user_id)
                user_info.update(page_info)
            
            # Create simplified metadata
            profile_info = ProfileInfo(
                profile_picture_url=user_info.get('picture', {}).get('data', {}).get('url'),
                verified=user_info.get('verified', False),
                external_url=user_info.get('link')
            )
            
            statistics = Statistics(
                follower_count=user_info.get('followers_count'),
                fan_count=user_info.get('fan_count')
            )
            
            business_info = BusinessInfo(
                category=user_info.get('category')
            )
            
            platform_specific = PlatformSpecific(
                platform_id=user_info['id'],
                username=user_info.get('username')
            )
            
            metadata = SocialAccountMetadata(
                profile_info=profile_info,
                statistics=statistics,
                business_info=business_info,
                platform_specific=platform_specific,
                last_updated=datetime.utcnow().isoformat(),
                data_source='facebook_graph_api'
            )
            
            return metadata.model_dump()
            
        except Exception as e:
            raise ServiceException(f"Failed to update Facebook metadata: {str(e)}", 500)
