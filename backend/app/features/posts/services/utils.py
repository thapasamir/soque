"""Utility functions for social media publishing services"""

import os
from typing import Optional, Tuple
from app.features.posts.services.constants import VIDEO_EXTENSIONS, IMAGE_MIME_TYPES, DEFAULT_IMAGE_MIME


def is_video_file(file_path_or_url: str) -> bool:
    """Check if file is a video based on extension"""
    file_lower = file_path_or_url.lower()
    return any(file_lower.endswith(ext) for ext in VIDEO_EXTENSIONS) or any(ext in file_lower for ext in VIDEO_EXTENSIONS)


def get_mime_type_from_file(file_path: str) -> str:
    """Get MIME type from file extension"""
    file_ext = os.path.splitext(file_path.lower())[1]
    return IMAGE_MIME_TYPES.get(file_ext, DEFAULT_IMAGE_MIME)


def extract_filename_from_url(url: str, fallback: Optional[str] = None) -> str:
    """Extract filename from URL"""
    # Remove query parameters
    clean_url = url.split('?')[0]
    filename = os.path.basename(clean_url)
    return filename if filename else (fallback or 'media.jpg')


def truncate_text(text: str, max_length: int, truncate_length: Optional[int] = None) -> str:
    """Truncate text to max length with ellipsis"""
    if truncate_length is None:
        truncate_length = max_length - 50
    
    if len(text) > max_length:
        return text[:truncate_length] + "..."
    return text


def build_success_response(
    platform_post_id: str,
    message: str,
    platform_response: Optional[dict] = None,
    published_at: Optional = None
) -> dict:
    """Build standardized success response"""
    from datetime import datetime
    
    return {
        "success": True,
        "platform_post_id": platform_post_id,
        "message": message,
        "published_at": published_at or datetime.utcnow(),
        "platform_response": platform_response or {}
    }


def extract_error_message(error_data: dict) -> Tuple[str, str]:
    """Extract error message and code from API error response"""
    error_obj = error_data.get('error', {})
    error_msg = error_obj.get('message', 'Unknown error')
    error_code = error_obj.get('code', 'Unknown')
    return error_msg, error_code

