from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File

from app.middleware.auth import get_current_user
from app.shared.media import get_media_service
from app.features.posts.controller.media_controller import MediaController
from app.features.posts.dto.response import MediaUploadResponse


router = APIRouter(prefix="/media", tags=["Media Upload"])


def get_media_controller() -> MediaController:
    """Dependency to get media controller"""
    media_service = get_media_service()
    return MediaController(media_service)


@router.post("/upload", response_model=dict)
async def upload_single_media(
    request: Request,
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    controller: MediaController = Depends(get_media_controller)
):
    """Upload a single media file"""
    return await controller.upload_single_media(request, file)


@router.post("/upload/multiple", response_model=dict)
async def upload_multiple_media(
    request: Request,
    files: List[UploadFile] = File(...),
    current_user = Depends(get_current_user),
    controller: MediaController = Depends(get_media_controller)
):
    """Upload multiple media files"""
    return await controller.upload_multiple_media(request, files)


@router.delete("/{file_id}", response_model=dict)
async def delete_media(
    file_id: str,
    request: Request,
    current_user = Depends(get_current_user),
    controller: MediaController = Depends(get_media_controller)
):
    """Delete a media file"""
    return await controller.delete_media(request, file_id)


@router.get("/{file_id}/info", response_model=dict)
async def get_media_info(
    file_id: str,
    request: Request,
    current_user = Depends(get_current_user),
    controller: MediaController = Depends(get_media_controller)
):
    """Get media file information"""
    return await controller.get_media_info(request, file_id)
