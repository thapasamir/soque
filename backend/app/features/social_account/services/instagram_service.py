from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import httpx
import logging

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

logger = logging.getLogger(__name__)


class InstagramService:
    """Service for Instagram-specific operations"""
    
    BASE_URL = "https://graph.instagram.com"
    FACEBOOK_BASE_URL = "https://graph.facebook.com/v23.0"
    
    async def get_instagram_accounts_from_pages(self, user_access_token: str) -> List[Dict[str, Any]]:
        """
        Get all Instagram Business Accounts from Facebook Pages the user has access to.
        
        Returns:
            List of dicts with instagram_account_id, page_id, page_token, and instagram_info
        """
        try:
            async with httpx.AsyncClient() as client:
                # Verify token
                user_info_response = await client.get(
                    f"{self.FACEBOOK_BASE_URL}/me",
                    params={"fields": "id,name", "access_token": user_access_token}
                )
                if user_info_response.status_code != 200:
                    error_data = user_info_response.json()
                    raise ServiceException(
                        f"Invalid Facebook access token: {error_data.get('error', {}).get('message', 'Unknown error')}",
                        400
                    )
                
                # Get Facebook Pages
                pages_data = []
                pages_response = await client.get(
                    f"{self.FACEBOOK_BASE_URL}/me/accounts",
                    params={
                        "fields": "id,name,access_token,instagram_business_account",
                        "access_token": user_access_token,
                        "limit": 100
                    }
                )
                
                if pages_response.status_code == 200:
                    pages_data = pages_response.json().get('data', [])
                else:
                    # Try fallback method
                    try:
                        me_response = await client.get(
                            f"{self.FACEBOOK_BASE_URL}/me",
                            params={
                                "fields": "accounts{id,name,access_token,instagram_business_account}",
                                "access_token": user_access_token
                            }
                        )
                        if me_response.status_code == 200:
                            pages_data = me_response.json().get('accounts', {}).get('data', [])
                    except Exception:
                        pass
                
                if not pages_data:
                    # Check permissions
                    app_access_token = f"{settings.FACEBOOK_APP_ID}|{settings.FACEBOOK_APP_SECRET}"
                    debug_response = await client.get(
                        f"{self.FACEBOOK_BASE_URL}/debug_token",
                        params={"input_token": user_access_token, "access_token": app_access_token}
                    )
                    
                    if debug_response.status_code == 200:
                        scopes = debug_response.json().get('data', {}).get('scopes', [])
                        if 'pages_show_list' not in scopes:
                            missing = [p for p in ['pages_show_list', 'pages_read_engagement', 'pages_manage_posts'] if p not in scopes]
                            raise ServiceException(
                                f"Missing required permissions: {', '.join(missing)}. "
                                "Please grant all permissions when connecting Instagram.",
                                400
                            )
                    
                    raise ServiceException(
                        "No Facebook Pages found. Please ensure you have admin access to a Facebook Page "
                        "and that 'pages_show_list' permission was granted during OAuth.",
                        400
                    )
                
                # Find Instagram accounts from pages
                instagram_accounts = []
                for page in pages_data:
                    page_id = page.get('id')
                    page_name = page.get('name')
                    page_token = page.get('access_token')
                    instagram_business_account = page.get('instagram_business_account')
                    
                    # If not in response, try querying page directly
                    if not instagram_business_account and page_id and page_token:
                        try:
                            # Try with page token first, then user token
                            for token in [page_token, user_access_token]:
                                page_response = await client.get(
                                    f"{self.FACEBOOK_BASE_URL}/{page_id}",
                                    params={
                                        "fields": "instagram_business_account{id,username,account_type}",
                                        "access_token": token
                                    }
                                )
                                if page_response.status_code == 200:
                                    page_data = page_response.json()
                                    instagram_business_account = page_data.get('instagram_business_account')
                                    if instagram_business_account:
                                        break
                        except Exception:
                            pass
                    
                    if instagram_business_account:
                        instagram_account_id = (
                            instagram_business_account.get('id') 
                            if isinstance(instagram_business_account, dict) 
                            else instagram_business_account
                        )
                        
                        if instagram_account_id and page_token:
                            try:
                                instagram_response = await client.get(
                                    f"{self.BASE_URL}/{instagram_account_id}",
                                    params={
                                        "fields": "id,username,account_type,media_count",
                                        "access_token": page_token
                                    }
                                )
                                
                                if instagram_response.status_code == 200:
                                    instagram_info = instagram_response.json()
                                    account_type = instagram_info.get('account_type')
                                    
                                    if account_type and account_type.upper() not in ['BUSINESS', 'CREATOR']:
                                        continue
                                    
                                    instagram_accounts.append({
                                        "instagram_account_id": instagram_account_id,
                                        "page_id": page_id,
                                        "page_token": page_token,
                                        "instagram_info": instagram_info,
                                        "page_name": page_name
                                    })
                            except Exception as e:
                                logger.error(f"Failed to get Instagram account info: {str(e)}")
                                continue
                
                if not instagram_accounts:
                    raise ServiceException(
                        "No Instagram Business Account found linked to your Facebook Pages.\n\n"
                        "Your Facebook Page exists, but Instagram is not linked to it via the Graph API.\n"
                        "Please link Instagram to your Facebook Page:\n\n"
                        "1. Go to your Facebook Page Settings → Linked Accounts → Instagram\n"
                        "2. Or from Instagram app: Edit Profile → Public Business Information → Page\n"
                        "3. Connect your Instagram Business/Creator account to the Page\n"
                        "4. Wait 2-3 minutes for the API to sync, then try again",
                        400
                    )
                
                return instagram_accounts
                
        except ServiceException:
            raise
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to get Instagram accounts: {str(e)}", 500)
    
    async def get_instagram_account_from_pages(self, user_access_token: str, instagram_account_id: Optional[str] = None) -> Dict[str, Any]:
        """Get a specific Instagram Business Account from Facebook Pages."""
        instagram_accounts = await self.get_instagram_accounts_from_pages(user_access_token)
        
        if instagram_account_id:
            for account in instagram_accounts:
                if account['instagram_account_id'] == instagram_account_id:
                    return account
            raise ServiceException(f"Instagram account {instagram_account_id} not found", 404)
        
        return instagram_accounts[0]
    
    async def verify_access_token(self, access_token: str) -> Dict[str, Any]:
        """Verify Instagram access token and get user info."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/me",
                    params={
                        "fields": "id,username,account_type,media_count",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Invalid Instagram access token: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                user_info = response.json()
                account_type = user_info.get('account_type')
                if account_type and account_type.upper() not in ['BUSINESS', 'CREATOR']:
                    raise ServiceException(
                        f"Instagram personal accounts are not supported. "
                        f"Please convert your account to Business or Creator account.",
                        400
                    )
                
                return user_info
        except ServiceException:
            raise
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to verify Instagram token: {str(e)}", 500)
    
    async def get_user_insights(self, access_token: str, user_id: str) -> Dict[str, Any]:
        """Get Instagram user insights"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{user_id}/insights",
                    params={
                        "metric": "follower_count,follows_count",
                        "period": "day",
                        "access_token": access_token
                    }
                )
                return response.json() if response.status_code == 200 else {"data": []}
        except Exception:
            return {"data": []}
    
    async def get_user_media(self, access_token: str, user_id: str, limit: int = 10) -> Dict[str, Any]:
        """Get user's Instagram media"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{user_id}/media",
                    params={
                        "fields": "id,caption,media_type,media_url,thumbnail_url,timestamp",
                        "limit": limit,
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Failed to get Instagram media: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to get Instagram media: {str(e)}", 500)
    
    def prepare_account_data(
        self, 
        user_id: int, 
        token_data: Dict[str, Any], 
        user_info: Dict[str, Any],
        scopes: Optional[str] = None,
        insights: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Prepare account data for database storage"""
        expires_at = None
        if token_data.get('expires_in'):
            expires_at = datetime.utcnow() + timedelta(seconds=int(token_data['expires_in']))
        
        profile_info = ProfileInfo(
            profile_picture_url=user_info.get('profile_picture_url'),
            verified=user_info.get('is_verified', False),
            external_url=f"https://instagram.com/{user_info.get('username', '')}"
        )
        
        statistics = Statistics(
            follower_count=user_info.get('followers_count')
        )
        
        business_info = BusinessInfo(
            category=user_info.get('category')
        )
        
        platform_specific = PlatformSpecific(
            platform_id=user_info['id'],
            username=user_info.get('username', ''),
            account_type=user_info.get('account_type')
        )
        
        metadata = SocialAccountMetadata(
            profile_info=profile_info,
            statistics=statistics,
            business_info=business_info,
            platform_specific=platform_specific,
            last_updated=datetime.utcnow().isoformat(),
            data_source='instagram_graph_api'
        )
        
        return {
            'user_id': user_id,
            'platform': SocialPlatform.INSTAGRAM,
            'platform_user_id': user_info['id'],
            'username': user_info.get('username', ''),
            'display_name': user_info.get('username', ''),
            'access_token': token_data['access_token'],
            'refresh_token': token_data.get('refresh_token'),
            'token_expires_at': expires_at,
            'status': SocialAccountStatus.ACTIVE,
            'account_metadata': metadata.model_dump()
        }
    
    async def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh Instagram access token"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://graph.instagram.com/refresh_access_token",
                    params={
                        "grant_type": "ig_refresh_token",
                        "access_token": refresh_token
                    }
                )
                
                if response.status_code != 200:
                    raise ServiceException("Failed to refresh Instagram token", 400)
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to refresh Instagram token: {str(e)}", 500)
    
    async def get_business_account_info(self, access_token: str, business_account_id: str) -> Dict[str, Any]:
        """Get Instagram Business Account information"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{business_account_id}",
                    params={
                        "fields": "id,username,name,biography,followers_count,follows_count,media_count,profile_picture_url",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Failed to get Instagram business account: {error_data.get('error', {}).get('message', 'Unknown error')}", 
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to get Instagram business account: {str(e)}", 500)
    
    async def verify_facebook_page_linking(
        self, 
        access_token: str, 
        instagram_account_id: str
    ) -> Dict[str, Any]:
        """Verify that Instagram account is linked to a Facebook Page"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{instagram_account_id}/insights",
                    params={
                        "metric": "impressions",
                        "period": "day",
                        "access_token": access_token
                    }
                )
                
                if response.status_code != 200:
                    return {
                        "linked": False,
                        "warning": "Unable to verify Facebook Page linking."
                    }
                
                return {"linked": True, "message": "Instagram account is properly linked to Facebook Page"}
        except Exception:
            return {"linked": False, "warning": "Could not verify Facebook Page linking"}
