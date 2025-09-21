from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import httpx
import base64
import hashlib
import secrets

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


class TwitterService:
    """Service for Twitter-specific operations"""
    
    BASE_URL = "https://api.twitter.com/2"
    
    async def verify_access_token(self, access_token: str) -> Dict[str, Any]:
        """Verify Twitter access token and get user info"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {access_token}"
                }
                response = await client.get(
                    f"{self.BASE_URL}/users/me",
                    headers=headers,
                    params={
                        "user.fields": "id,name,username,description,profile_image_url,public_metrics,verified,created_at"
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    raise ServiceException(
                        f"Invalid Twitter access token: {error_data.get('detail', 'Unknown error')}",
                        400
                    )
                
                return response.json()
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to verify Twitter token: {str(e)}", 500)
    
    def prepare_account_data(
        self,
        user_id: int,
        token_data: Dict[str, Any],
        user_info: Dict[str, Any],
        scope: Optional[str] = None,
        insights: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Prepare account data for storage"""
        data = user_info.get('data', {})
        
        # Extract user metrics
        metrics = data.get('public_metrics', {})
        stats = Statistics(
            follower_count=metrics.get('followers_count', 0),
            fan_count=None  # Twitter doesn't have fan_count
        )
        
        profile_info = ProfileInfo(
            profile_picture_url=data.get('profile_image_url'),
            verified=data.get('verified', False),
            external_url=None  # Twitter doesn't provide this in user endpoint
        )
        
        business_info = BusinessInfo(
            category=None  # Twitter doesn't have category in user endpoint
        )
        
        platform_specific = PlatformSpecific(
            platform_id=data.get('id', ''),
            username=data.get('username')
        )
        
        metadata = SocialAccountMetadata(
            profile_info=profile_info,
            statistics=stats,
            business_info=business_info,
            platform_specific=platform_specific,
            last_updated=datetime.utcnow().isoformat(),
            data_source='twitter_api_v2'
        )
        
        expires_at = None
        if token_data.get('expires_in'):
            expires_at = datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
        
        return {
            'user_id': user_id,
            'platform': SocialPlatform.TWITTER,
            'platform_user_id': data.get('id'),
            'username': data.get('username'),
            'display_name': data.get('name'),
            'access_token': token_data.get('access_token'),
            'refresh_token': token_data.get('refresh_token'),
            'token_expires_at': expires_at,
            'status': SocialAccountStatus.ACTIVE,
            'is_active': True,
            'account_metadata': metadata.model_dump() if hasattr(metadata, 'model_dump') else metadata.dict()
        }
    
    def generate_code_verifier_and_challenge(self) -> tuple[str, str]:
        """Generate PKCE code verifier and challenge for OAuth 2.0"""
        # Generate code_verifier (43-128 characters, URL-safe base64)
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
        
        # Generate code_challenge (SHA256 hash of verifier)
        code_challenge = base64.urlsafe_b64encode(
            hashlib.sha256(code_verifier.encode('utf-8')).digest()
        ).decode('utf-8').rstrip('=')
        
        return code_verifier, code_challenge

