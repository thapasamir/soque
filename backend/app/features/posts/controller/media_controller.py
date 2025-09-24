from typing import List, Dict, Any
from fastapi import UploadFile, Request, HTTPException

from app.shared.media import BaseMediaService
from app.features.posts.dto.response import MediaUploadResponse
from app.shared.response import ServerResponse
from app.shared.exceptions import ServiceException
from app.middleware.auth import get_request_user


class MediaController:
    """Controller for media upload operations"""
    
    def __init__(self, media_service: BaseMediaService):
        self.media_service = media_service
    
    async def upload_single_media(self, request: Request, file: UploadFile) -> Dict[str, Any]:
        """Upload a single media file"""
        try:
            current_user = get_request_user(request)
            result = await self.media_service.upload_media(file, current_user.id)
            return ServerResponse.success(result, "Media uploaded successfully").to_dict()
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def upload_multiple_media(self, request: Request, files: List[UploadFile]) -> Dict[str, Any]:
        """Upload multiple media files"""
        try:
            current_user = get_request_user(request)
            results = await self.media_service.upload_multiple_media(files, current_user.id)
            return ServerResponse.success(results, f"Successfully uploaded {len(results)} files").to_dict()
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def delete_media(self, request: Request, file_id: str) -> Dict[str, Any]:
        """Delete a media file"""
        try:
            current_user = get_request_user(request)
            # TODO: Add validation that user owns this media file
            success = await self.media_service.delete_media(file_id)
            if success:
                return ServerResponse.success(None, "Media deleted successfully").to_dict()
            else:
                raise HTTPException(status_code=404, detail="Media file not found")
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_media_info(self, request: Request, file_id: str) -> Dict[str, Any]:
        """Get media file information"""
        try:
            current_user = get_request_user(request)
            # TODO: Add validation that user owns this media file
            media_info = await self.media_service.get_media_info(file_id)
            if not media_info:
                raise HTTPException(status_code=404, detail="Media file not found")
            return ServerResponse.success(media_info, "Media info retrieved successfully").to_dict()
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
