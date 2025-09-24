from app.core.config import settings
from app.shared.media.base_media_service import BaseMediaService
from app.shared.media.media_service import MediaService
from app.shared.media.s3_media_service import S3MediaService


def get_media_service() -> BaseMediaService:
    """
    Factory function to get the appropriate media service based on environment configuration.
    
    Returns:
        BaseMediaService: Local MediaService for development, S3MediaService for production (if configured)
    """
    if settings.USE_S3_FOR_MEDIA and settings.AWS_ACCESS_KEY_ID and settings.AWS_S3_BUCKET_NAME:
        return S3MediaService()
    else:
        return MediaService()

