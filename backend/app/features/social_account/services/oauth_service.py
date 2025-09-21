"""
OAuth service for handling social media authentication flows.

This service manages OAuth 2.0 flows for multiple social media platforms,
including platform-specific implementations like PKCE for Twitter.
"""
import base64
import secrets
import urllib.parse
from typing import Dict, Any, Optional, Tuple
import httpx

from app.features.social_account.models.social_account import SocialPlatform
from app.features.social_account.config.oauth_config import OAuthConfig
from app.features.social_account.dto.request import OAuthInitiateRequest, OAuthCallbackRequest
from app.features.social_account.dto.response import OAuthInitiateResponse
from app.features.social_account.services.twitter_service import TwitterService
from app.shared.exceptions import ServiceException


class OAuthService:
    """Service for handling OAuth flows for social media platforms."""
    
    def __init__(self):
        self.oauth_config = OAuthConfig()
        self.twitter_service = TwitterService()
    
    def generate_oauth_state(self) -> str:
        """Generate a secure random state token for OAuth."""
        return secrets.token_urlsafe(32)
    
    def initiate_oauth_flow(self, request: OAuthInitiateRequest, user_id: int) -> OAuthInitiateResponse:
        """
        Initiate OAuth flow for a platform.
        
        Args:
            request: OAuth initiation request with platform and redirect URI
            user_id: ID of the user initiating the OAuth flow
            
        Returns:
            OAuthInitiateResponse with authorization URL and state
            
        Raises:
            ServiceException: If OAuth is not configured for the platform or initiation fails
        """
        platform_config = self._get_platform_config(request.platform)
        state_token = self.generate_oauth_state()
        
        # Build base authorization parameters
        auth_params = self._build_base_auth_params(
            platform_config, 
            request, 
            user_id, 
            state_token
        )
        
        # Add platform-specific parameters
        self._add_platform_specific_params(auth_params, request.platform, platform_config, state_token)
        
        authorization_url = self._build_authorization_url(platform_config, auth_params)
        
        return OAuthInitiateResponse(
            authorization_url=authorization_url,
            state=state_token,
            platform=request.platform
        )
    
    async def handle_oauth_callback(
        self, 
        callback_request: OAuthCallbackRequest
    ) -> Tuple[Dict[str, Any], str]:
        """
        Handle OAuth callback and exchange authorization code for access token.
        
        Args:
            callback_request: OAuth callback request with code, state, and platform
            
        Returns:
            Tuple of (token_data, user_id) where token_data contains access_token and related info
            
        Raises:
            ServiceException: If OAuth callback processing fails
        """
        self._validate_oauth_callback(callback_request)
        
        user_id, code_verifier = self._parse_oauth_state(callback_request.state)
        platform_config = self._get_platform_config(callback_request.platform)
        redirect_uri = callback_request.redirect_uri or platform_config["redirect_uri"]
        
        token_data = await self._exchange_code_for_token(
            code=callback_request.code,
            redirect_uri=redirect_uri,
            platform_config=platform_config,
            platform=callback_request.platform,
            code_verifier=code_verifier
        )
        
        return token_data, user_id
    
    async def refresh_oauth_token(
        self, 
        refresh_token: str, 
        platform: SocialPlatform
    ) -> Dict[str, Any]:
        """
        Refresh OAuth access token using refresh token.
        
        Args:
            refresh_token: The refresh token to use
            platform: The platform to refresh token for
            
        Returns:
            Dictionary containing new access_token and refresh_token
            
        Raises:
            ServiceException: If token refresh fails
        """
        platform_config = self._get_platform_config(platform)
        
        refresh_params = {
            "client_id": platform_config["client_id"],
            "client_secret": platform_config["client_secret"],
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                platform_config["token_url"],
                data=refresh_params,
                headers={"Accept": "application/json"}
            )
            
            if response.status_code != 200:
                error_data = self._parse_error_response(response)
                error_msg = error_data.get('error_description', 'Unknown error')
                raise ServiceException(f"Token refresh failed: {error_msg}", 400)
            
            return response.json()
    
    # Private helper methods
    
    def _get_platform_config(self, platform: SocialPlatform) -> Dict[str, Any]:
        """Get OAuth configuration for a platform."""
        platform_config = self.oauth_config.get_platform_config(platform.value)
        if not platform_config:
            raise ServiceException(f"OAuth not configured for {platform.value}", 400)
        return platform_config
    
    def _build_base_auth_params(
        self,
        platform_config: Dict[str, Any],
        request: OAuthInitiateRequest,
        user_id: int,
        state_token: str
    ) -> Dict[str, Any]:
        """Build base OAuth authorization parameters."""
        return {
            "client_id": platform_config["client_id"],
            "redirect_uri": request.redirect_uri or platform_config["redirect_uri"],
            "scope": request.scopes or platform_config["scope"],
            "response_type": "code",
            "state": f"{user_id}:{state_token}"
        }
    
    def _add_platform_specific_params(
        self,
        auth_params: Dict[str, Any],
        platform: SocialPlatform,
        platform_config: Dict[str, Any],
        state_token: str
    ) -> None:
        """Add platform-specific parameters to authorization URL."""
        if platform == SocialPlatform.FACEBOOK:
            auth_params["display"] = "popup"
        elif platform == SocialPlatform.TWITTER:
            # Twitter requires PKCE (Proof Key for Code Exchange)
            code_verifier, code_challenge = self.twitter_service.generate_code_verifier_and_challenge()
            auth_params["code_challenge"] = code_challenge
            auth_params["code_challenge_method"] = platform_config.get("code_challenge_method", "S256")
            # Embed code_verifier in state for later retrieval
            user_id, _ = auth_params["state"].split(":", 1)
            auth_params["state"] = f"{user_id}:{state_token}:{code_verifier}"
    
    def _build_authorization_url(
        self,
        platform_config: Dict[str, Any],
        auth_params: Dict[str, Any]
    ) -> str:
        """Build the complete authorization URL."""
        return f"{platform_config['authorize_url']}?{urllib.parse.urlencode(auth_params)}"
    
    def _validate_oauth_callback(self, callback_request: OAuthCallbackRequest) -> None:
        """Validate OAuth callback request for errors."""
        if callback_request.error:
            error_msg = callback_request.error_description or callback_request.error
            raise ServiceException(f"OAuth error: {callback_request.error} - {error_msg}", 400)
    
    def _parse_oauth_state(self, state_with_user: str) -> Tuple[str, Optional[str]]:
        """
        Parse OAuth state parameter and extract user ID and optional code_verifier.
        
        State format: "user_id:random_state" or "user_id:random_state:code_verifier" (for Twitter)
        
        Returns:
            Tuple of (user_id, code_verifier) where code_verifier is None for non-PKCE flows
        """
        try:
            # URL decode the state parameter (it might be encoded when returned)
            decoded_state = urllib.parse.unquote(state_with_user)
        except Exception:
            decoded_state = state_with_user
        
        parts = decoded_state.split(":")
        if len(parts) < 2:
            raise ServiceException("Invalid OAuth state parameter format", 400)
        
        user_id = parts[0]
        code_verifier = None
        
        # Extract code_verifier if present (for Twitter PKCE)
        if len(parts) > 2:
            try:
                code_verifier = urllib.parse.unquote(parts[2])
            except Exception:
                code_verifier = parts[2]
        
        return user_id, code_verifier
    
    async def _exchange_code_for_token(
        self, 
        code: str, 
        redirect_uri: str, 
        platform_config: Dict[str, Any],
        platform: SocialPlatform,
        code_verifier: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code from OAuth provider
            redirect_uri: Redirect URI used in authorization request
            platform_config: Platform OAuth configuration
            platform: The social platform
            code_verifier: PKCE code verifier (required for Twitter)
            
        Returns:
            Dictionary containing access_token, refresh_token, and token metadata
        """
        token_params = self._build_token_params(
            platform_config, code, redirect_uri, platform, code_verifier
        )
        headers = self._build_token_headers(platform_config, platform)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                platform_config["token_url"],
                data=token_params,
                headers=headers
            )
            
            if response.status_code != 200:
                error_data = self._parse_error_response(response)
                error_msg = self._format_token_error(error_data, platform, redirect_uri, code_verifier)
                raise ServiceException(f"Token exchange failed: {error_msg}", 400)
            
            return response.json()
    
    def _build_token_params(
        self,
        platform_config: Dict[str, Any],
        code: str,
        redirect_uri: str,
        platform: SocialPlatform,
        code_verifier: Optional[str]
    ) -> Dict[str, Any]:
        """Build token exchange request parameters."""
        params = {
            "client_id": platform_config["client_id"],
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code"
        }
        
        # Twitter requires PKCE (code_verifier), others use client_secret
        if platform == SocialPlatform.TWITTER and code_verifier:
            params["code_verifier"] = code_verifier
        else:
            params["client_secret"] = platform_config["client_secret"]
        
        return params
    
    def _build_token_headers(
        self,
        platform_config: Dict[str, Any],
        platform: SocialPlatform
    ) -> Dict[str, str]:
        """Build headers for token exchange request."""
        headers = {"Accept": "application/json"}
        
        # Twitter uses Basic Auth for client credentials
        if platform == SocialPlatform.TWITTER:
            credentials = f"{platform_config['client_id']}:{platform_config['client_secret']}"
            encoded_credentials = base64.b64encode(credentials.encode()).decode()
            headers["Authorization"] = f"Basic {encoded_credentials}"
        
        return headers
    
    def _parse_error_response(self, response: httpx.Response) -> Dict[str, Any]:
        """Parse error response from OAuth provider."""
        content_type = response.headers.get("content-type", "")
        if content_type.startswith("application/json"):
            try:
                return response.json()
            except Exception:
                return {}
        return {}
    
    def _format_token_error(
        self,
        error_data: Dict[str, Any],
        platform: SocialPlatform,
        redirect_uri: str,
        code_verifier: Optional[str]
    ) -> str:
        """Format token exchange error message with debug information."""
        error_msg = error_data.get('error_description', error_data.get('error', 'Unknown error'))
        
        # Add debug info for Twitter
        if platform == SocialPlatform.TWITTER:
            debug_info = [
                f"Using PKCE: {code_verifier is not None}",
                f"Redirect URI: {redirect_uri}"
            ]
            error_msg = f"{error_msg} ({', '.join(debug_info)})"
        
        return error_msg
