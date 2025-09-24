import os
import uuid
import aiofiles
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import UploadFile

from app.features.posts.dto.request import MediaUploadRequest
from app.features.posts.dto.response import MediaUploadResponse
from app.shared.media.base_media_service import BaseMediaService
from app.shared.exceptions import ServiceException


class MediaService(BaseMediaService):
    """Service for handling media upload and processing"""
    
    def __init__(self, upload_dir: str = "uploads", max_file_size: int = 100 * 1024 * 1024):
        self.upload_dir = upload_dir
        self.max_file_size = max_file_size  # 100MB for all files
        self.supported_types = [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'video/mp4', 'video/avi', 'video/mov', 'video/wmv'
        ]
        
        # Ensure upload directory exists
        os.makedirs(upload_dir, exist_ok=True)
    
    async def upload_media(self, file: UploadFile, user_id: int) -> MediaUploadResponse:
        """Upload media file"""
        try:
            # Validate file
            await self._validate_file(file)
            
            # Generate unique filename
            file_id = str(uuid.uuid4())
            file_extension = self._get_file_extension(file.filename)
            media_type = self._get_media_type(file.content_type)
            
            # Create filename and path
            filename = f"{file_id}{file_extension}"
            file_path = os.path.join(self.upload_dir, filename)
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            # Get file info
            file_size = len(content)
            file_url = f"/uploads/{filename}"  # Relative URL
            
            return MediaUploadResponse(
                file_id=file_id,
                file_url=file_url,
                file_name=file.filename,
                media_type=media_type,
                file_size=file_size,
                mime_type=file.content_type
            )
            
        except Exception as e:
            raise ServiceException(f"Failed to upload media: {str(e)}", 500)
    
    async def upload_multiple_media(self, files: List[UploadFile], user_id: int) -> List[MediaUploadResponse]:
        """Upload multiple media files"""
        if len(files) > 10:
            raise ServiceException("Maximum 10 files allowed per upload", 400)
        
        results = []
        for file in files:
            try:
                result = await self.upload_media(file, user_id)
                results.append(result)
            except Exception as e:
                # Continue with other files, but log the error
                print(f"Failed to upload file {file.filename}: {str(e)}")
                continue
        
        if not results:
            raise ServiceException("No files were successfully uploaded", 400)
        
        return results
    
    async def delete_media(self, file_id: str) -> bool:
        """Delete media file"""
        try:
            # Find and delete the file
            for extension in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".avi", ".mov", ".wmv"]:
                file_path = os.path.join(self.upload_dir, f"{file_id}{extension}")
                if os.path.exists(file_path):
                    os.remove(file_path)
                    return True
            
            return False
            
        except Exception as e:
            raise ServiceException(f"Failed to delete media: {str(e)}", 500)
    
    async def get_media_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get information about uploaded media"""
        try:
            # Find the file
            for extension in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".avi", ".mov", ".wmv"]:
                file_path = os.path.join(self.upload_dir, f"{file_id}{extension}")
                if os.path.exists(file_path):
                    stat = os.stat(file_path)
                    media_type = "image" if extension.lower() in [".jpg", ".jpeg", ".png", ".gif", ".webp"] else "video"
                    return {
                        "file_id": file_id,
                        "file_path": file_path,
                        "file_size": stat.st_size,
                        "media_type": media_type,
                        "created_at": datetime.fromtimestamp(stat.st_ctime),
                        "modified_at": datetime.fromtimestamp(stat.st_mtime)
                    }
            
            return None
            
        except Exception as e:
            raise ServiceException(f"Failed to get media info: {str(e)}", 500)
    
    async def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""
        # Check content type
        if file.content_type not in self.supported_types:
            raise ServiceException(f"Unsupported file type: {file.content_type}", 400)
        
        # Check file size (read content to get actual size)
        content = await file.read()
        file_size = len(content)
        
        # Reset file pointer
        await file.seek(0)
        
        # Check size limit
        if file_size > self.max_file_size:
            raise ServiceException(f"File too large. Maximum size: {self.max_file_size // (1024*1024)}MB", 400)
        
        # Validate filename
        if not file.filename or len(file.filename) > 255:
            raise ServiceException("Invalid filename", 400)
    
    def _get_file_extension(self, filename: str) -> str:
        """Get file extension from filename"""
        if not filename:
            return ""
        return os.path.splitext(filename)[1].lower()
    
    def _get_media_type(self, content_type: str) -> str:
        """Determine media type from content type"""
        image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        video_types = ['video/mp4', 'video/avi', 'video/mov', 'video/wmv']
        
        if content_type in image_types:
            return "image"
        elif content_type in video_types:
            return "video"
        else:
            raise ServiceException(f"Unsupported media type: {content_type}", 400)
    
    def get_full_media_url(self, file_url: str) -> str:
        """Get full URL from file_url (constructs if relative, returns as-is if absolute)"""
        from app.core.config import settings
        
        # If already a full URL, return as is
        if file_url.startswith(('http://', 'https://')):
            return file_url
        
        # Construct full URL from backend URL + file_url
        base_url = getattr(settings, 'BACKEND_URL', 'http://localhost:9000')
        
        # Ensure file_url starts with /uploads
        if file_url.startswith('/uploads'):
            # Keep as is - static files are mounted at both /uploads and /api/v1/uploads
            return f"{base_url.rstrip('/')}{file_url}"
        elif file_url.startswith('/'):
            # If it starts with / but not /uploads, prepend /uploads
            return f"{base_url.rstrip('/')}/uploads{file_url}"
        else:
            # Relative path, prepend /uploads/
            return f"{base_url.rstrip('/')}/uploads/{file_url}"
    
    async def download_media_from_url(self, media_url: str) -> tuple[bytes, str]:
        """
        Download media file from URL and return file content and MIME type
        
        Args:
            media_url: Full URL to the media file
            
        Returns:
            Tuple of (file_content: bytes, mime_type: str)
            
        Raises:
            ServiceException: If download fails
        """
        import httpx
        
        try:
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Downloading media from URL: {media_url}")
            
            # Check if URL is accessible (basic validation)
            if not media_url or not media_url.startswith(('http://', 'https://')):
                raise ServiceException(f"Invalid media URL: {media_url}. URL must start with http:// or https://", 400)
            
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(media_url, timeout=30.0, follow_redirects=True)
                    response.raise_for_status()
                except httpx.HTTPStatusError as e:
                    logger.error(f"HTTP error downloading {media_url}: status={e.response.status_code}, response={e.response.text[:200]}")
                    raise ServiceException(f"Failed to download media: HTTP {e.response.status_code} - {e.response.text[:100]}", 500)
                except httpx.RequestError as e:
                    logger.error(f"Request error downloading {media_url}: {str(e)}")
                    raise ServiceException(f"Failed to download media from {media_url}: {str(e)}", 500)
                
                # Get file content
                file_content = response.content
                
                logger.debug(f"Downloaded {len(file_content) if file_content else 0} bytes, Content-Type: {response.headers.get('content-type', 'unknown')}")
                
                # Validate that we actually got content
                if not file_content or len(file_content) == 0:
                    raise ServiceException(f"Downloaded file from {media_url} is empty", 400)
                
                # Check if we got an HTML error page instead of media
                if file_content.startswith(b'<') or b'<!DOCTYPE' in file_content[:100] or b'<html' in file_content[:100].lower():
                    error_preview = file_content[:200].decode('utf-8', errors='ignore')
                    raise ServiceException(f"Downloaded content from {media_url} appears to be HTML (likely an error page): {error_preview}", 400)
                
                # Determine MIME type from URL extension or Content-Type header
                content_type = response.headers.get('content-type', '')
                if content_type and content_type.startswith(('image/', 'video/')):
                    mime_type = content_type.split(';')[0].strip()
                else:
                    # Fallback to extension-based detection
                    file_ext = os.path.splitext(media_url.split('?')[0])[1].lower()
                    mime_type_map = {
                        '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
                        '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp',
                        '.mp4': 'video/mp4', '.mov': 'video/quicktime', '.avi': 'video/x-msvideo',
                        '.wmv': 'video/x-ms-wmv'
                    }
                    mime_type = mime_type_map.get(file_ext, 'image/jpeg')
                
                return file_content, mime_type
                
        except httpx.RequestError as e:
            raise ServiceException(f"Failed to download media from URL: {str(e)}", 500)
        except Exception as e:
            raise ServiceException(f"Error downloading media: {str(e)}", 500)

