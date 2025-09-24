from typing import Dict, Any, List, Optional
import httpx
import logging
from datetime import datetime

from app.features.social_account.models.social_account import SocialAccount
from app.shared.exceptions import ServiceException
from app.features.posts.services.utils import (
    truncate_text, build_success_response, extract_error_message
)

logger = logging.getLogger(__name__)


class TwitterPublishService:
    """Service for publishing content to Twitter/X"""
    
    BASE_URL = "https://api.twitter.com/2"
    MEDIA_URL = "https://upload.twitter.com/1.1"  # Media upload uses v1.1
    
    # Twitter limits
    MAX_TWEET_LENGTH = 280  # Standard tweets
    MAX_MEDIA_PER_TWEET = 4
    
    async def publish_to_twitter(
        self,
        social_account: SocialAccount,
        content: str,
        media_urls: Optional[List[str]] = None,
        media_paths: Optional[List[str]] = None,
        hashtags: Optional[List[str]] = None,
        media_service = None,
        media_info: Optional[List[Dict[str, Any]]] = None,
        title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Publish content to Twitter
        
        Args:
            social_account: User's Twitter social account
            content: Post content/message
            media_urls: List of media URLs to attach
            media_paths: List of media file paths to attach
            hashtags: List of hashtags to include
            title: Post title (optional, will be combined with content)
            
        Returns:
            Dict with tweet_id, status, and platform response
        """
        try:
            access_token = social_account.access_token
            
            # Prepare tweet text with title and content
            tweet_text = self._prepare_tweet_text(content, hashtags, title)
            
            # Validate tweet length
            if len(tweet_text) > self.MAX_TWEET_LENGTH:
                tweet_text = truncate_text(tweet_text, self.MAX_TWEET_LENGTH)
            
            # Handle media posting
            if media_paths and len(media_paths) > 0:
                return await self._post_with_media_files(
                    access_token,
                    tweet_text,
                    media_paths
                )
            elif media_urls and len(media_urls) > 0:
                # Download media from URLs and upload
                return await self._post_with_media_urls(
                    access_token,
                    tweet_text,
                    media_urls,
                    media_service
                )
            else:
                # Text-only tweet
                return await self._post_text_only(
                    access_token,
                    tweet_text
                )
                
        except ServiceException:
            raise
        except Exception as e:
            logger.error(f"Failed to publish to Twitter: {str(e)}")
            raise ServiceException(f"Failed to publish to Twitter: {str(e)}", 500)
    
    def _prepare_tweet_text(
        self, 
        content: str, 
        hashtags: Optional[List[str]] = None,
        title: Optional[str] = None
    ) -> str:
        """
        Prepare tweet text combining title and content with title emphasized.
        
        Twitter doesn't support markdown, so we use formatting like:
        - Title in all caps (if short enough)
        - Separator line with dashes
        - Line breaks for visual separation
        """
        parts = []
        
        # Add title if provided (make it stand out)
        if title and title.strip():
            title_text = title.strip()
            # Use all caps for short titles (<= 50 chars), otherwise use title case
            if len(title_text) <= 50:
                title_text = title_text.upper()
            
            # Add title with separator
            parts.append(title_text)
            parts.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")  # Unicode box drawing character for separator
        
        # Add content
        if content and content.strip():
            parts.append(content.strip())
        
        # Combine title and content
        text = "\n\n".join(parts) if parts else ""
        
        # Add hashtags at the end
        if hashtags:
            hashtag_text = " ".join([f"#{tag.replace('#', '')}" for tag in hashtags])
            if text:
                text = f"{text}\n\n{hashtag_text}"
            else:
                text = hashtag_text
        
        return text
    
    async def _post_text_only(self, access_token: str, text: str) -> Dict[str, Any]:
        """Post a text-only tweet"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "text": text
                }
                
                response = await client.post(
                    f"{self.BASE_URL}/tweets",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code not in [200, 201]:
                    error_data = response.json()
                    error_msg = extract_error_message(error_data)
                    raise ServiceException(
                        f"Failed to post tweet: {error_msg}",
                        response.status_code
                    )
                
                result = response.json()
                tweet_data = result.get('data', {})
                
                return build_success_response(
                    platform_post_id=tweet_data.get('id'),
                    platform_response=result,
                    message="Tweet posted successfully"
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting tweet: {str(e)}", 500)
    
    async def _post_with_media_files(
        self,
        access_token: str,
        text: str,
        media_paths: List[str]
    ) -> Dict[str, Any]:
        """Post tweet with media files"""
        if len(media_paths) > self.MAX_MEDIA_PER_TWEET:
            media_paths = media_paths[:self.MAX_MEDIA_PER_TWEET]
        
        # Upload media and get media IDs
        media_ids = []
        for media_path in media_paths:
            media_id = await self._upload_media_file(access_token, media_path)
            if media_id:
                media_ids.append(media_id)
        
        if not media_ids:
            # Fallback to text-only if media upload fails
            return await self._post_text_only(access_token, text)
        
        return await self._post_tweet_with_media_ids(access_token, text, media_ids)
    
    async def _post_with_media_urls(
        self,
        access_token: str,
        text: str,
        media_urls: List[str],
        media_service = None
    ) -> Dict[str, Any]:
        """Post tweet with media URLs"""
        if len(media_urls) > self.MAX_MEDIA_PER_TWEET:
            media_urls = media_urls[:self.MAX_MEDIA_PER_TWEET]
        
        # Download media from URLs and upload
        media_ids = []
        for media_url in media_urls:
            try:
                # Download media from URL
                if media_service:
                    # Use media service to download
                    file_content, mime_type = await media_service.download_media_from_url(media_url)
                    # Upload directly from bytes
                    media_id = await self._upload_media_bytes(
                        access_token,
                        file_content,
                        media_url
                    )
                    if media_id:
                        media_ids.append(media_id)
                else:
                    # Direct download and upload
                    async with httpx.AsyncClient() as client:
                        media_response = await client.get(media_url, timeout=30.0)
                        if media_response.status_code == 200:
                            # Upload directly from bytes
                            media_id = await self._upload_media_bytes(
                                access_token,
                                media_response.content,
                                media_url
                            )
                            if media_id:
                                media_ids.append(media_id)
            except Exception as e:
                logger.error(f"Failed to upload media from URL {media_url}: {str(e)}")
                continue
        
        if not media_ids:
            # Fallback to text-only if media upload fails
            return await self._post_text_only(access_token, text)
        
        return await self._post_tweet_with_media_ids(access_token, text, media_ids)
    
    async def _upload_media_file(self, access_token: str, media_path: str) -> Optional[str]:
        """Upload media file to Twitter"""
        try:
            import aiofiles
            import mimetypes
            
            # Get file MIME type
            mime_type, _ = mimetypes.guess_type(media_path)
            if not mime_type:
                mime_type = "image/jpeg"
            
            async with aiofiles.open(media_path, 'rb') as f:
                media_data = await f.read()
            
            return await self._upload_media_bytes(access_token, media_data, media_path)
            
        except Exception as e:
            logger.error(f"Failed to upload media file {media_path}: {str(e)}")
            return None
    
    async def _upload_media_bytes(
        self,
        access_token: str,
        media_data: bytes,
        filename: str
    ) -> Optional[str]:
        """Upload media bytes to Twitter"""
        try:
            import mimetypes
            
            # Get MIME type
            mime_type, _ = mimetypes.guess_type(filename)
            if not mime_type:
                mime_type = "image/jpeg"
            
            # Twitter media upload (v1.1)
            async with httpx.AsyncClient(timeout=60.0) as client:
                headers = {
                    "Authorization": f"Bearer {access_token}"
                }
                
                files = {
                    "media": (filename, media_data, mime_type)
                }
                
                response = await client.post(
                    f"{self.MEDIA_URL}/media/upload.json",
                    headers=headers,
                    files=files
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get('media_id_string')
                else:
                    error_data = response.json()
                    logger.error(f"Media upload failed: {error_data}")
                    return None
                    
        except Exception as e:
            logger.error(f"Failed to upload media bytes: {str(e)}")
            return None
    
    async def _post_tweet_with_media_ids(
        self,
        access_token: str,
        text: str,
        media_ids: List[str]
    ) -> Dict[str, Any]:
        """Post tweet with media IDs"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "text": text,
                    "media": {
                        "media_ids": media_ids
                    }
                }
                
                response = await client.post(
                    f"{self.BASE_URL}/tweets",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code not in [200, 201]:
                    error_data = response.json()
                    error_msg = extract_error_message(error_data)
                    raise ServiceException(
                        f"Failed to post tweet with media: {error_msg}",
                        response.status_code
                    )
                
                result = response.json()
                tweet_data = result.get('data', {})
                
                return build_success_response(
                    platform_post_id=tweet_data.get('id'),
                    platform_response=result,
                    message="Tweet with media posted successfully"
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting tweet: {str(e)}", 500)
    
    async def delete_tweet(self, social_account: SocialAccount, tweet_id: str) -> bool:
        """Delete a tweet"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {
                    "Authorization": f"Bearer {social_account.access_token}"
                }
                
                response = await client.delete(
                    f"{self.BASE_URL}/tweets/{tweet_id}",
                    headers=headers
                )
                
                return response.status_code in [200, 204]
                
        except Exception as e:
            logger.error(f"Failed to delete tweet: {str(e)}")
            return False

