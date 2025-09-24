from typing import Dict, Any, List, Optional
import httpx
import asyncio
from datetime import datetime

from app.features.social_account.models.social_account import SocialAccount
from app.shared.exceptions import ServiceException
from app.features.posts.services.constants import (
    VIDEO_PROCESSING_POLL_INTERVAL, VIDEO_PROCESSING_MAX_ATTEMPTS,
    INSTAGRAM_CAPTION_MAX_LENGTH, INSTAGRAM_CAPTION_TRUNCATE_LENGTH,
    INSTAGRAM_STATUS_FINISHED, INSTAGRAM_STATUS_ERROR,
    INSTAGRAM_STATUS_IN_PROGRESS, INSTAGRAM_STATUS_PUBLISHED, REQUEST_TIMEOUT
)
from app.features.posts.services.utils import (
    is_video_file, truncate_text, build_success_response, extract_error_message
)


class InstagramPublishService:
    """Service for publishing content to Instagram (posts, stories, etc.)"""
    
    BASE_URL = "https://graph.instagram.com"
    
    async def publish_to_instagram(
        self,
        social_account: SocialAccount,
        caption: str,
        media_url: str,  # Instagram requires media
        hashtags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Publish content to Instagram Business account
        
        Args:
            social_account: User's Instagram social account
            caption: Post caption
            media_url: Media URL (required for Instagram)
            hashtags: List of hashtags to include
            
        Returns:
            Dict with post_id, status, and platform response
        """
        try:
            if not media_url:
                raise ServiceException("Instagram posts require media (image or video)", 400)
            
            # Prepare caption with hashtags
            full_caption = self._prepare_instagram_caption(caption, hashtags)
            
            # Determine media type
            is_video = is_video_file(media_url)
            
            if is_video:
                return await self._post_video(
                    social_account.access_token,
                    social_account.platform_user_id,
                    media_url,
                    full_caption
                )
            else:
                return await self._post_image(
                    social_account.access_token,
                    social_account.platform_user_id,
                    media_url,
                    full_caption
                )
                
        except Exception as e:
            raise ServiceException(f"Failed to post to Instagram: {str(e)}", 500)
    
    async def _post_image(
        self,
        access_token: str,
        user_id: str,
        image_url: str,
        caption: str
    ) -> Dict[str, Any]:
        """Post image to Instagram"""
        try:
            # Step 1: Create media container
            container_id = await self._create_media_container(
                access_token, user_id, image_url, caption, "IMAGE"
            )
            
            # Step 2: Publish media container
            return await self._publish_media_container(access_token, user_id, container_id)
            
        except Exception as e:
            raise ServiceException(f"Failed to post image to Instagram: {str(e)}")
    
    async def _post_video(
        self,
        access_token: str,
        user_id: str,
        video_url: str,
        caption: str
    ) -> Dict[str, Any]:
        """Post video to Instagram"""
        try:
            # Step 1: Create media container for video
            container_id = await self._create_media_container(
                access_token, user_id, video_url, caption, "VIDEO"
            )
            
            # Step 2: Wait for video processing (Instagram requirement)
            await self._wait_for_video_processing(access_token, container_id)
            
            # Step 3: Publish media container
            return await self._publish_media_container(access_token, user_id, container_id)
            
        except Exception as e:
            raise ServiceException(f"Failed to post video to Instagram: {str(e)}")
    
    async def _create_media_container(
        self,
        access_token: str,
        user_id: str,
        media_url: str,
        caption: str,
        media_type: str
    ) -> str:
        """Create Instagram media container"""
        try:
            async with httpx.AsyncClient() as client:
                data = {
                    "media_type": media_type,
                    "caption": caption,
                    "access_token": access_token
                }
                
                if media_type == "IMAGE":
                    data["image_url"] = media_url
                else:  # VIDEO
                    data["video_url"] = media_url
                
                response = await client.post(
                    f"{self.BASE_URL}/{user_id}/media",
                    data=data,
                    timeout=REQUEST_TIMEOUT
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Instagram API error creating container: {error_msg}")
                
                result = response.json()
                container_id = result.get("id")
                
                if not container_id:
                    raise ServiceException("No container ID returned from Instagram")
                
                return container_id
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error creating Instagram container: {str(e)}")
    
    async def _wait_for_video_processing(self, access_token: str, container_id: str) -> None:
        """Wait for Instagram video processing to complete"""
        attempt = 0
        
        try:
            async with httpx.AsyncClient() as client:
                while attempt < VIDEO_PROCESSING_MAX_ATTEMPTS:
                    response = await client.get(
                        f"{self.BASE_URL}/{container_id}",
                        params={
                            "fields": "status_code",
                            "access_token": access_token
                        },
                        timeout=REQUEST_TIMEOUT
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        status_code = result.get("status_code")
                        
                        if status_code == INSTAGRAM_STATUS_FINISHED:
                            return  # Video processing complete
                        elif status_code == INSTAGRAM_STATUS_ERROR:
                            raise ServiceException("Instagram video processing failed")
                        elif status_code in [INSTAGRAM_STATUS_IN_PROGRESS, INSTAGRAM_STATUS_PUBLISHED]:
                            await asyncio.sleep(VIDEO_PROCESSING_POLL_INTERVAL)
                            attempt += 1
                        else:
                            # Unknown status, wait and retry
                            await asyncio.sleep(VIDEO_PROCESSING_POLL_INTERVAL)
                            attempt += 1
                    else:
                        # API error, wait and retry
                        await asyncio.sleep(VIDEO_PROCESSING_POLL_INTERVAL)
                        attempt += 1
                
                raise ServiceException("Instagram video processing timeout")
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error waiting for video processing: {str(e)}")
    
    async def _publish_media_container(
        self,
        access_token: str,
        user_id: str,
        container_id: str
    ) -> Dict[str, Any]:
        """Publish Instagram media container"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/{user_id}/media_publish",
                    data={
                        "creation_id": container_id,
                        "access_token": access_token
                    },
                    timeout=REQUEST_TIMEOUT
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Instagram API error publishing: {error_msg}")
                
                result = response.json()
                return build_success_response(
                    platform_post_id=result.get("id"),
                    message="Posted successfully to Instagram",
                    platform_response=result
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error publishing to Instagram: {str(e)}")
    
    def _prepare_instagram_caption(self, caption: str, hashtags: Optional[List[str]] = None) -> str:
        """Prepare caption for Instagram with hashtags and length validation"""
        full_caption = caption or ""
        
        if hashtags:
            hashtag_string = " ".join(hashtags)
            if full_caption:
                full_caption = f"{full_caption}\n\n{hashtag_string}"
            else:
                full_caption = hashtag_string
        
        return truncate_text(full_caption, INSTAGRAM_CAPTION_MAX_LENGTH, INSTAGRAM_CAPTION_TRUNCATE_LENGTH)
    
    async def delete_instagram_post(
        self,
        social_account: SocialAccount,
        platform_post_id: str
    ) -> Dict[str, Any]:
        """Delete a post from Instagram"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.BASE_URL}/{platform_post_id}",
                    params={"access_token": social_account.access_token}
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Failed to delete Instagram post: {error_msg}")
                
                return {
                    "success": True,
                    "message": "Post deleted successfully from Instagram"
                }
                
        except Exception as e:
            raise ServiceException(f"Failed to delete Instagram post: {str(e)}")
    
    async def get_post_insights(
        self,
        social_account: SocialAccount,
        platform_post_id: str
    ) -> Dict[str, Any]:
        """Get Instagram post insights/analytics"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.BASE_URL}/{platform_post_id}/insights",
                    params={
                        "metric": "impressions,reach,likes,comments,shares,saved",
                        "access_token": social_account.access_token
                    }
                )
                
                if response.status_code != 200:
                    error_data = response.json()
                    # Not all accounts have access to insights, so this might fail
                    return {"insights": None, "error": error_data.get('error', {}).get('message')}
                
                return {"insights": response.json(), "error": None}
                
        except Exception as e:
            return {"insights": None, "error": str(e)}
