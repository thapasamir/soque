from typing import Dict, Any, List, Optional
import httpx
import json
import os
import aiofiles
import logging
from datetime import datetime

from app.features.social_account.models.social_account import SocialAccount
from app.shared.exceptions import ServiceException
from app.features.posts.services.constants import (
    UPLOAD_TIMEOUT, REQUEST_TIMEOUT, FACEBOOK_MESSAGE_MAX_LENGTH, 
    FACEBOOK_MESSAGE_TRUNCATE_LENGTH
)
from app.features.posts.services.utils import (
    is_video_file, get_mime_type_from_file, extract_filename_from_url,
    truncate_text, build_success_response, extract_error_message
)


class FacebookPublishService:
    """Service for publishing content to Facebook (posts, stories, etc.)"""
    
    BASE_URL = "https://graph.facebook.com/v23.0"
    
    async def publish_to_facebook(
        self,
        social_account: SocialAccount,
        content: str,
        facebook_page_id: str,  # Specific Facebook page to post to
        media_urls: Optional[List[str]] = None,
        media_paths: Optional[List[str]] = None,
        hashtags: Optional[List[str]] = None,
        media_service = None,
        media_info: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Publish content to Facebook page
        
        Args:
            social_account: User's Facebook social account
            content: Post content/message
            media_urls: List of media URLs to attach
            hashtags: List of hashtags to include
            
        Returns:
            Dict with post_id, status, and platform response
        """
        try:
            # Get page access token for the specific page
            page_access_token = await self._get_page_access_token(
                social_account.access_token, 
                facebook_page_id
            )
            
            # Prepare post content
            message = self._prepare_facebook_message(content, hashtags)
            
            # Handle media posting
            # Prefer file paths over URLs for direct upload
            if media_paths and len(media_paths) > 0:
                if len(media_paths) == 1:
                    # Single media post
                    return await self._post_single_media_file(
                        page_access_token,
                        facebook_page_id,
                        message,
                        media_paths[0]
                    )
                else:
                    # Multiple media post (album)
                    return await self._post_multiple_media_files(
                        page_access_token,
                        facebook_page_id,
                        message,
                        media_paths
                    )
            elif media_urls and len(media_urls) > 0:
                if len(media_urls) == 1:
                    # Single media post
                    return await self._post_single_media(
                        page_access_token,
                        facebook_page_id,
                        message,
                        media_urls[0]
                    )
                else:
                    # Multiple media post (album)
                    return await self._post_multiple_media(
                        page_access_token,
                        facebook_page_id,
                        message,
                        media_urls,
                        media_service,
                        media_info
                    )
            else:
                # Text-only post
                return await self._post_text_only(
                    page_access_token,
                    facebook_page_id,
                    message
                )
                
        except Exception as e:
            raise ServiceException(f"Failed to post to Facebook: {str(e)}", 500)
    
    async def _get_page_access_token(self, user_access_token: str, page_id: str) -> str:
        """Get page access token from user access token"""
        try:
            async with httpx.AsyncClient() as client:
                # Request page token with all necessary permissions
                response = await client.get(
                    f"{self.BASE_URL}/me/accounts",
                    params={
                        "access_token": user_access_token,
                        "fields": "id,access_token,name,category"  # Get additional info for debugging
                    }
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Failed to get page token: {error_msg}")
                
                data = response.json()
                for page in data.get('data', []):
                    if page['id'] == page_id:
                        return page['access_token']
                
                raise ServiceException("Page not found or no access to page")
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error getting page token: {str(e)}")
    
    async def _post_text_only(
        self, 
        page_access_token: str, 
        page_id: str, 
        message: str
    ) -> Dict[str, Any]:
        """Post text-only content to Facebook"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.BASE_URL}/{page_id}/feed",
                    data={
                        "message": message,
                        "access_token": page_access_token
                    }
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Facebook API error: {error_msg}")
                
                result = response.json()
                return build_success_response(
                    platform_post_id=result.get("id"),
                    message="Posted successfully to Facebook",
                    platform_response=result
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting to Facebook: {str(e)}")
    
    async def _post_single_media(
        self,
        page_access_token: str,
        page_id: str,
        message: str,
        media_url: str
    ) -> Dict[str, Any]:
        """Post single media (photo/video) to Facebook"""
        try:
            async with httpx.AsyncClient() as client:
                is_video = is_video_file(media_url)
                endpoint = f"{self.BASE_URL}/{page_id}/{'videos' if is_video else 'photos'}"
                
                response = await client.post(
                    endpoint,
                    data={
                        "url": media_url,
                        "message" if not is_video else "description": message,
                        "access_token": page_access_token
                    },
                    timeout=REQUEST_TIMEOUT
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Facebook API error: {error_msg}")
                
                result = response.json()
                media_type = 'video' if is_video else 'photo'
                return build_success_response(
                    platform_post_id=result.get("id"),
                    message=f"Posted {media_type} successfully to Facebook",
                    platform_response=result
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting media to Facebook: {str(e)}")
    
    async def _post_single_media_file(
        self,
        page_access_token: str,
        page_id: str,
        message: str,
        file_path: str
    ) -> Dict[str, Any]:
        """Post single media file directly (photo/video) to Facebook"""
        try:
            if not os.path.exists(file_path):
                raise ServiceException(f"File not found: {file_path}")
            
            is_video = is_video_file(file_path)
            endpoint = f"{self.BASE_URL}/{page_id}/{'videos' if is_video else 'photos'}"
            
            async with httpx.AsyncClient() as client:
                async with aiofiles.open(file_path, 'rb') as f:
                    file_content = await f.read()
                
                filename = os.path.basename(file_path)
                mime_type = 'video/mp4' if is_video else get_mime_type_from_file(file_path)
                files = {'source': (filename, file_content, mime_type)}
                data = {
                    "description" if is_video else "message": message,
                    "access_token": page_access_token
                }
                response = await client.post(
                    endpoint,
                    data=data,
                    files=files,
                    timeout=UPLOAD_TIMEOUT
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Facebook API error: {error_msg}")
                
                result = response.json()
                media_type = 'video' if is_video else 'photo'
                return build_success_response(
                    platform_post_id=result.get("id"),
                    message=f"Posted {media_type} successfully to Facebook",
                    platform_response=result
                )
                
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting media to Facebook: {str(e)}")
        except FileNotFoundError:
            raise ServiceException(f"File not found: {file_path}")
    
    async def _post_multiple_media_files(
        self,
        page_access_token: str,
        page_id: str,
        message: str,
        file_paths: List[str]
    ) -> Dict[str, Any]:
        """Post multiple media files directly as album to Facebook"""
        
        try:
            media_ids = []
            upload_errors = []
            
            async with httpx.AsyncClient() as client:
                # Upload each media file as unpublished first (then attach to feed post)
                for idx, file_path in enumerate(file_paths):
                    if not os.path.exists(file_path):
                        upload_errors.append(f"Media {idx + 1}: File not found - {file_path}")
                        continue
                    
                    is_video = is_video_file(file_path)
                    
                    # Facebook albums only support photos, not videos
                    if not is_video:
                        try:
                            async with aiofiles.open(file_path, 'rb') as f:
                                file_content = await f.read()
                            
                            mime_type = get_mime_type_from_file(file_path)
                            files = {'source': (os.path.basename(file_path), file_content, mime_type)}
                            
                            response = await client.post(
                                f"{self.BASE_URL}/{page_id}/photos",
                                data={
                                    "published": "false",  # Required for attached_media
                                    "access_token": page_access_token
                                },
                                files=files,
                                timeout=UPLOAD_TIMEOUT
                            )
                            
                            if response.status_code == 200:
                                result = response.json()
                                photo_id = result.get("id")
                                if photo_id:
                                    media_ids.append({"media_fbid": photo_id})
                                else:
                                    upload_errors.append(f"Media {idx + 1}: No photo ID returned from Facebook")
                            else:
                                error_msg, error_code = extract_error_message(response.json())
                                if error_code == 200:
                                    upload_errors.append(
                                        f"Media {idx + 1}: ({error_code}) {error_msg} - "
                                        f"This error suggests the page access token may need re-authentication "
                                        f"or the app needs 'pages_manage_posts' permission approval from Facebook."
                                    )
                                else:
                                    upload_errors.append(f"Media {idx + 1}: ({error_code}) {error_msg}")
                        except httpx.RequestError as e:
                            upload_errors.append(f"Media {idx + 1}: Network error - {str(e)}")
                        except Exception as e:
                            upload_errors.append(f"Media {idx + 1}: {str(e)}")
                    else:
                        upload_errors.append(f"Media {idx + 1}: Videos are not supported in Facebook albums")
                
                # Create feed post with attached media (album)
                if media_ids:
                    # Format attached_media as JSON array string
                    attached_media = json.dumps(media_ids)
                    
                    album_response = await client.post(
                        f"{self.BASE_URL}/{page_id}/feed",
                        data={
                            "message": message,
                            "attached_media": attached_media,
                            "access_token": page_access_token
                        },
                        timeout=REQUEST_TIMEOUT
                    )
                    
                    if album_response.status_code != 200:
                        error_msg, error_code = extract_error_message(album_response.json())
                        error_detail = f" ({error_code})" if error_code != 'Unknown' else ""
                        if upload_errors:
                            raise ServiceException(
                                f"Facebook album creation error{error_detail}: {error_msg}. Upload errors: {'; '.join(upload_errors)}"
                            )
                        raise ServiceException(f"Facebook album creation error{error_detail}: {error_msg}")
                    
                    result = album_response.json()
                    warning_msg = f" (Note: {len(upload_errors)} media failed to upload)" if upload_errors else ""
                    
                    return build_success_response(
                        platform_post_id=result.get("id"),
                        message=f"Posted album with {len(media_ids)} media to Facebook{warning_msg}",
                        platform_response=result
                    )
                else:
                    # No media successfully uploaded
                    error_details = "; ".join(upload_errors) if upload_errors else "All media uploads failed"
                    raise ServiceException(
                        f"Failed to upload any media for album. Errors: {error_details}"
                    )
                    
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting album to Facebook: {str(e)}")
    
    async def _post_multiple_media(
        self,
        page_access_token: str,
        page_id: str,
        message: str,
        media_urls: List[str],
        media_service = None,
        media_info: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Post multiple media as album to Facebook - downloads from URLs and uploads directly"""
        logger = logging.getLogger(__name__)
        
        try:
            media_ids = []
            upload_errors = []
            
            async with httpx.AsyncClient() as client:
                # Download each media file and upload directly to Facebook
                for idx, media_url in enumerate(media_urls):
                    is_video = is_video_file(media_url)
                    
                    # Facebook albums only support photos, not videos
                    if not is_video:
                        try:
                            logger.info(f"[{idx + 1}/{len(media_urls)}] Downloading media from URL: {media_url}")
                            
                            # Validate URL format
                            if not media_url or not media_url.startswith(('http://', 'https://')):
                                error_msg = f"Media {idx + 1}: Invalid URL format: {media_url}"
                                logger.error(error_msg)
                                upload_errors.append(error_msg)
                                continue
                            
                            # Use MediaService to download file content
                            if media_service:
                                file_content, mime_type = await media_service.download_media_from_url(media_url)
                            else:
                                from app.shared.media import get_media_service
                                service = get_media_service()
                                file_content, mime_type = await service.download_media_from_url(media_url)
                            
                            logger.info(f"[{idx + 1}/{len(media_urls)}] Downloaded: size={len(file_content) if file_content else 0} bytes, mime_type={mime_type}")
                            
                            # Validate file content
                            if not file_content or len(file_content) == 0:
                                error_msg = f"Media {idx + 1}: Downloaded file is empty from URL: {media_url}"
                                logger.error(error_msg)
                                upload_errors.append(error_msg)
                                continue
                            
                            # Check if downloaded content is actually an HTML error page
                            if file_content.startswith(b'<') or b'<!DOCTYPE' in file_content[:100] or b'<html' in file_content[:100].lower():
                                error_msg = f"Media {idx + 1}: Downloaded content appears to be HTML (likely an error page) from URL: {media_url}"
                                logger.error(f"{error_msg}, content preview: {file_content[:200]}")
                                upload_errors.append(error_msg)
                                continue
                            
                            # Validate that it's actually an image (check magic bytes)
                            is_valid_image = file_content.startswith((
                                b'\xff\xd8\xff',  # JPEG
                                b'\x89PNG\r\n\x1a\n',  # PNG
                                b'GIF87a',  # GIF87
                                b'GIF89a',  # GIF89
                                b'RIFF',  # WebP (RIFF...WEBP)
                                b'BM',  # BMP
                            ))
                            
                            if not is_valid_image:
                                # Check if it's a valid image by MIME type
                                if not mime_type or not mime_type.startswith('image/'):
                                    error_msg = f"Media {idx + 1}: Invalid image file format. Magic bytes: {file_content[:10]}, MIME type: {mime_type}"
                                    logger.error(error_msg)
                                    upload_errors.append(f"Media {idx + 1}: Invalid image file format")
                                    continue
                                else:
                                    logger.warning(f"Media {idx + 1}: Magic bytes don't match standard formats, but MIME type is {mime_type}, proceeding...")
                            
                            # Use saved filename from media_info if available, otherwise extract from URL
                            if media_info and idx < len(media_info) and media_info[idx].get("filename"):
                                filename = media_info[idx]["filename"]
                            else:
                                filename = extract_filename_from_url(media_url, f'photo_{idx + 1}.jpg')
                            
                            # Ensure filename has proper extension based on MIME type
                            if not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                                # Add extension based on MIME type
                                ext_map = {
                                    'image/jpeg': '.jpg',
                                    'image/png': '.png',
                                    'image/gif': '.gif',
                                    'image/webp': '.webp'
                                }
                                ext = ext_map.get(mime_type, '.jpg')
                                if not filename.endswith(ext):
                                    filename = f"{filename}{ext}" if '.' not in filename else filename.rsplit('.', 1)[0] + ext
                            
                            # Log file info for debugging
                            logger.info(f"Uploading media {idx + 1} to Facebook: filename={filename}, size={len(file_content)}, mime_type={mime_type}, page_id={page_id}")
                            
                            # httpx multipart upload format: field_name -> (filename, file_content, content_type)
                            # Facebook expects the field name to be 'source'
                            # Ensure file_content is bytes
                            if not isinstance(file_content, bytes):
                                raise ValueError(f"File content must be bytes, got {type(file_content)}")
                            
                            # Verify file content is not empty before upload
                            if len(file_content) == 0:
                                raise ValueError("File content is empty, cannot upload")
                            
                            files = {'source': (filename, file_content, mime_type)}
                            
                            # Prepare form data
                            form_data = {
                                "published": "false",
                                "access_token": page_access_token
                            }
                            
                            logger.info(f"Uploading to Facebook: filename={filename}, size={len(file_content)} bytes, mime_type={mime_type}, page_id={page_id}")
                            
                            upload_response = await client.post(
                                f"{self.BASE_URL}/{page_id}/photos",
                                data=form_data,
                                files=files,
                                timeout=UPLOAD_TIMEOUT
                            )
                            
                            logger.info(f"Facebook upload response for media {idx + 1}: status={upload_response.status_code}")
                            
                            if upload_response.status_code == 200:
                                result = upload_response.json()
                                photo_id = result.get("id")
                                if photo_id:
                                    media_ids.append({"media_fbid": photo_id})
                                    logger.info(f"Successfully uploaded media {idx + 1}, photo_id={photo_id}")
                                else:
                                    error_msg = f"Media {idx + 1}: No photo ID returned. Response: {result}"
                                    logger.error(error_msg)
                                    upload_errors.append(f"Media {idx + 1}: No photo ID returned")
                            else:
                                # Log the full response for debugging
                                try:
                                    error_data = upload_response.json()
                                    logger.error(f"Facebook upload failed for media {idx + 1}: status={upload_response.status_code}, response={error_data}, url={media_url}, filename={filename}, file_size={len(file_content)}")
                                    error_msg, error_code = extract_error_message(error_data)
                                    upload_errors.append(f"Media {idx + 1}: ({error_code}) {error_msg}")
                                except Exception as parse_error:
                                    response_text = upload_response.text[:500] if hasattr(upload_response, 'text') else str(upload_response.content[:500])
                                    logger.error(f"Failed to parse Facebook error response: {parse_error}, status={upload_response.status_code}, body={response_text}")
                                    upload_errors.append(f"Media {idx + 1}: Upload failed with status {upload_response.status_code}")
                        except httpx.RequestError as e:
                            error_msg = f"Media {idx + 1}: Network error downloading from {media_url} - {str(e)}"
                            logger.error(error_msg, exc_info=True)
                            upload_errors.append(error_msg)
                        except Exception as e:
                            error_msg = f"Media {idx + 1}: Error processing {media_url} - {type(e).__name__}: {str(e)}"
                            logger.error(error_msg, exc_info=True)
                            upload_errors.append(error_msg)
                    else:
                        upload_errors.append(f"Media {idx + 1}: Videos are not supported in albums")
                
                # Validate that we have at least one media uploaded
                if not media_ids:
                    error_details = '; '.join(upload_errors) if upload_errors else "No media files were processed"
                    logger.error(f"Failed to upload any media for album to page {page_id}. Errors: {error_details}")
                    if upload_errors:
                        raise ServiceException(
                            f"Failed to upload any media for album. Errors: {error_details}"
                        )
                    raise ServiceException("No media files were successfully uploaded")
                
                # Create album with all media
                if media_ids:
                    # Format attached_media as JSON array string
                    attached_media = json.dumps(media_ids)
                    
                    album_response = await client.post(
                        f"{self.BASE_URL}/{page_id}/feed",
                        data={
                            "message": message,
                            "attached_media": attached_media,
                            "access_token": page_access_token
                        },
                        timeout=REQUEST_TIMEOUT
                    )
                    
                    if album_response.status_code != 200:
                        error_msg, _ = extract_error_message(album_response.json())
                        if upload_errors:
                            raise ServiceException(
                                f"Facebook album creation error: {error_msg}. Upload errors: {'; '.join(upload_errors)}"
                            )
                        raise ServiceException(f"Facebook album creation error: {error_msg}")
                    
                    result = album_response.json()
                    warning_msg = f" (Note: {len(upload_errors)} media failed to upload)" if upload_errors else ""
                    
                    return build_success_response(
                        platform_post_id=result.get("id"),
                        message=f"Posted album with {len(media_ids)} media to Facebook{warning_msg}",
                        platform_response=result
                    )
                else:
                    # No media successfully uploaded
                    error_details = "; ".join(upload_errors) if upload_errors else "All media uploads failed"
                    raise ServiceException(
                        f"Failed to upload any media for album. Errors: {error_details}"
                    )
                    
        except httpx.RequestError as e:
            raise ServiceException(f"Network error posting album to Facebook: {str(e)}")
    
    def _prepare_facebook_message(self, content: str, hashtags: Optional[List[str]] = None) -> str:
        """Prepare message content for Facebook with hashtags and length validation"""
        message = content
        
        if hashtags:
            hashtag_string = " ".join(hashtags)
            message = f"{content}\n\n{hashtag_string}"
        
        return truncate_text(message, FACEBOOK_MESSAGE_MAX_LENGTH, FACEBOOK_MESSAGE_TRUNCATE_LENGTH)
    
    async def delete_facebook_post(
        self, 
        social_account: SocialAccount, 
        platform_post_id: str
    ) -> Dict[str, Any]:
        """Delete a post from Facebook"""
        try:
            page_access_token = await self._get_page_access_token(
                social_account.access_token,
                social_account.platform_user_id
            )
            
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.BASE_URL}/{platform_post_id}",
                    params={"access_token": page_access_token}
                )
                
                if response.status_code != 200:
                    error_msg, _ = extract_error_message(response.json())
                    raise ServiceException(f"Failed to delete Facebook post: {error_msg}")
                
                return {
                    "success": True,
                    "message": "Post deleted successfully from Facebook"
                }
                
        except Exception as e:
            raise ServiceException(f"Failed to delete Facebook post: {str(e)}")
