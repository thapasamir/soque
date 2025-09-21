"""
OAuth configuration for social media platforms
"""
from typing import Dict, Any
from app.core.config import settings


class OAuthConfig:
    """OAuth configuration for different platforms"""
    
    @staticmethod
    def get_facebook_config() -> Dict[str, Any]:
        """Get Facebook OAuth configuration"""
        return {
            "client_id": settings.FACEBOOK_APP_ID,
            "client_secret": settings.FACEBOOK_APP_SECRET,
            "authorize_url": "https://www.facebook.com/v23.0/dialog/oauth",
            "token_url": "https://graph.facebook.com/v23.0/oauth/access_token",
            "user_info_url": "https://graph.facebook.com/me",
            "scope": "public_profile,email,pages_show_list,pages_read_engagement,pages_manage_posts,pages_manage_metadata,pages_read_user_content,business_management",
            "redirect_uri": f"{settings.OAUTH_BASE_REDIRECT_URI}/facebook",
            "config_id": "YOUR_CONFIG_ID_HERE"  # Replace with actual config_id from Facebook Login Configuration
        }
    
    @staticmethod
    def get_instagram_config() -> Dict[str, Any]:
        """
        Get Instagram OAuth configuration
        Note: Instagram uses Facebook Login - use Facebook OAuth with instagram_basic, 
        instagram_content_publish, and pages permissions for Instagram Business accounts
        """
        return {
            "client_id": settings.INSTAGRAM_APP_ID or settings.FACEBOOK_APP_ID,  # Instagram uses Facebook App ID
            "client_secret": settings.INSTAGRAM_APP_SECRET or settings.FACEBOOK_APP_SECRET,
            "authorize_url": "https://www.facebook.com/v23.0/dialog/oauth",
            "token_url": "https://graph.facebook.com/v23.0/oauth/access_token",
            "user_info_url": "https://graph.facebook.com/me",
            "scope": "instagram_basic,instagram_content_publish,instagram_manage_comments,instagram_manage_insights,pages_show_list,pages_read_engagement",
            "redirect_uri": f"{settings.OAUTH_BASE_REDIRECT_URI}/instagram"
        }
    
    @staticmethod
    def get_twitter_config() -> Dict[str, Any]:
        """Get Twitter OAuth configuration"""
        return {
            "client_id": settings.TWITTER_CLIENT_ID,
            "client_secret": settings.TWITTER_CLIENT_SECRET,
            "authorize_url": "https://twitter.com/i/oauth2/authorize",
            "token_url": "https://api.twitter.com/2/oauth2/token",
            "user_info_url": "https://api.twitter.com/2/users/me",
            "scope": "tweet.read tweet.write users.read offline.access",
            "redirect_uri": f"{settings.OAUTH_BASE_REDIRECT_URI}/twitter",
            "response_type": "code",
            "code_challenge_method": "S256"
        }
    
    @staticmethod
    def get_platform_config(platform: str) -> Dict[str, Any]:
        """Get configuration for a specific platform"""
        configs = {
            "facebook": OAuthConfig.get_facebook_config(),
            "instagram": OAuthConfig.get_instagram_config(),
            "twitter": OAuthConfig.get_twitter_config()
        }
        return configs.get(platform.lower(), {})
