import os
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from fastapi import UploadFile
import boto3
from botocore.exceptions import ClientError

from app.features.posts.dto.response import MediaUploadResponse
from app.shared.media.base_media_service import BaseMediaService
from app.shared.exceptions import ServiceException
from app.core.config import settings


class S3MediaService(BaseMediaService):
    """Service for handling media upload and processing using AWS S3"""
    
    def __init__(self, max_file_size: int = 100 * 1024 * 1024):
        self.max_file_size = max_file_size  # 100MB for all files
        self.supported_types = [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'video/mp4', 'video/avi', 'video/mov', 'video/wmv'
        ]
        
        # Validate S3 configuration
        if not settings.AWS_ACCESS_KEY_ID or not settings.AWS_SECRET_ACCESS_KEY:
            raise ServiceException("AWS credentials not configured. Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.", 500)
        if not settings.AWS_S3_BUCKET_NAME:
            raise ServiceException("AWS S3 bucket name not configured. Please set AWS_S3_BUCKET_NAME.", 500)
        
        # Initialize S3 client
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.AWS_S3_BUCKET_NAME
        self.s3_base_url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com"
    
    async def upload_media(self, file: UploadFile, user_id: int) -> MediaUploadResponse:
        """Upload media file to S3"""
        try:
            # Validate file
            await self._validate_file(file)
            
            # Generate unique filename
            file_id = str(uuid.uuid4())
            file_extension = self._get_file_extension(file.filename)
            media_type = self._get_media_type(file.content_type)
            
            # Create S3 key (path)
            s3_key = f"uploads/{file_id}{file_extension}"
            
            # Read file content
            content = await file.read()
            file_size = len(content)
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=content,
                ContentType=file.content_type,
                Metadata={
                    'original_filename': file.filename or '',
                    'user_id': str(user_id),
                    'uploaded_at': datetime.utcnow().isoformat()
                }
            )
            
            # Construct S3 URL
            file_url = f"/{s3_key}"  # Store relative path, will be converted to full URL when needed
            
            return MediaUploadResponse(
                file_id=file_id,
                file_url=file_url,
                file_name=file.filename,
                media_type=media_type,
                file_size=file_size,
                mime_type=file.content_type
            )
            
        except ClientError as e:
            raise ServiceException(f"Failed to upload media to S3: {str(e)}", 500)
        except Exception as e:
            raise ServiceException(f"Failed to upload media: {str(e)}", 500)
    
    async def upload_multiple_media(self, files: List[UploadFile], user_id: int) -> List[MediaUploadResponse]:
        """Upload multiple media files to S3"""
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
        """Delete media file from S3"""
        try:
            # Try to find and delete the file
            for extension in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".avi", ".mov", ".wmv"]:
                s3_key = f"uploads/{file_id}{extension}"
                try:
                    self.s3_client.delete_object(Bucket=self.bucket_name, Key=s3_key)
                    return True
                except ClientError:
                    continue
            
            return False
            
        except Exception as e:
            raise ServiceException(f"Failed to delete media from S3: {str(e)}", 500)
    
    async def get_media_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get information about uploaded media from S3"""
        try:
            # Try to find the file
            for extension in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".avi", ".mov", ".wmv"]:
                s3_key = f"uploads/{file_id}{extension}"
                try:
                    response = self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
                    media_type = "image" if extension.lower() in [".jpg", ".jpeg", ".png", ".gif", ".webp"] else "video"
                    return {
                        "file_id": file_id,
                        "file_path": s3_key,
                        "file_size": response.get('ContentLength', 0),
                        "media_type": media_type,
                        "created_at": response.get('LastModified'),
                        "modified_at": response.get('LastModified')
                    }
                except ClientError:
                    continue
            
            return None
            
        except Exception as e:
            raise ServiceException(f"Failed to get media info from S3: {str(e)}", 500)
    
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
        """Get full S3 URL from file_url"""
        # If already a full URL (S3 or other), return as is
        if file_url.startswith(('http://', 'https://')):
            return file_url
        
        # Construct full S3 URL
        if file_url.startswith('/'):
            # Remove leading slash and construct S3 URL
            s3_key = file_url.lstrip('/')
            return f"{self.s3_base_url}/{s3_key}"
        else:
            return f"{self.s3_base_url}/uploads/{file_url}"
    
    async def download_media_from_url(self, media_url: str) -> tuple[bytes, str]:
        """
        Download media file from S3 URL and return file content and MIME type
        
        Args:
            media_url: Full S3 URL or relative path to the media file
            
        Returns:
            Tuple of (file_content: bytes, mime_type: str)
            
        Raises:
            ServiceException: If download fails
        """
        import httpx
        
        try:
            # Get full S3 URL if relative path provided
            if not media_url.startswith(('http://', 'https://')):
                media_url = self.get_full_media_url(media_url)
            
            # Download from S3 URL
            async with httpx.AsyncClient() as client:
                response = await client.get(media_url, timeout=30.0, follow_redirects=True)
                response.raise_for_status()
                
                # Get file content
                file_content = response.content
                
                # Validate that we actually got content
                if not file_content or len(file_content) == 0:
                    raise ServiceException(f"Downloaded file from S3 URL {media_url} is empty", 400)
                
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
            raise ServiceException(f"Failed to download media from S3 URL: {str(e)}", 500)
        except Exception as e:
            raise ServiceException(f"Error downloading media from S3: {str(e)}", 500)

