from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from fastapi import UploadFile

from app.features.posts.dto.response import MediaUploadResponse


class BaseMediaService(ABC):
    """Abstract base class for media services"""
    
    @abstractmethod
    async def upload_media(self, file: UploadFile, user_id: int) -> MediaUploadResponse:
        """Upload a single media file"""
        pass
    
    @abstractmethod
    async def upload_multiple_media(self, files: List[UploadFile], user_id: int) -> List[MediaUploadResponse]:
        """Upload multiple media files"""
        pass
    
    @abstractmethod
    async def delete_media(self, file_id: str) -> bool:
        """Delete a media file"""
        pass
    
    @abstractmethod
    async def get_media_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a media file"""
        pass
    
    @abstractmethod
    def get_full_media_url(self, file_url: str) -> str:
        """Get full URL from file_url (constructs if relative, returns as-is if absolute)"""
        pass
    
    @abstractmethod
    async def download_media_from_url(self, media_url: str) -> tuple[bytes, str]:
        """Download media file from URL and return file content and MIME type"""
        pass

