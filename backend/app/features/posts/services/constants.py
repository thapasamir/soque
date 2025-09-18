"""Constants for social media publishing services"""

# Video file extensions
VIDEO_EXTENSIONS = ['.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv', '.webm']

# Image MIME types mapping
IMAGE_MIME_TYPES = {
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.gif': 'image/gif',
    '.webp': 'image/webp',
    '.bmp': 'image/bmp',
    '.svg': 'image/svg+xml',
}

# Default MIME types
DEFAULT_IMAGE_MIME = 'image/jpeg'
DEFAULT_VIDEO_MIME = 'video/mp4'

# API timeouts (in seconds)
UPLOAD_TIMEOUT = 60.0
REQUEST_TIMEOUT = 30.0
VIDEO_PROCESSING_POLL_INTERVAL = 10
VIDEO_PROCESSING_MAX_ATTEMPTS = 30  # 30 * 10 seconds = 5 minutes

# Content limits
FACEBOOK_MESSAGE_MAX_LENGTH = 63000
FACEBOOK_MESSAGE_TRUNCATE_LENGTH = 62950
INSTAGRAM_CAPTION_MAX_LENGTH = 2200
INSTAGRAM_CAPTION_TRUNCATE_LENGTH = 2150

# Instagram status codes
INSTAGRAM_STATUS_FINISHED = "FINISHED"
INSTAGRAM_STATUS_ERROR = "ERROR"
INSTAGRAM_STATUS_IN_PROGRESS = "IN_PROGRESS"
INSTAGRAM_STATUS_PUBLISHED = "PUBLISHED"

