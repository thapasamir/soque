from typing import List, Optional, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    PROJECT_NAME: str = "Soque API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30  # 30 days
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://samirthapa@localhost/soque"
    
    @validator("DATABASE_URL", pre=True)
    def get_database_url(cls, v: Optional[str]) -> str:
        """Get database URL with environment variable support"""
        if v and v != "postgresql+asyncpg://samirthapa@localhost/soque":
            return v
            
        # Check if we have PostgreSQL environment variables
        postgres_host = os.getenv("POSTGRES_HOST", "localhost")
        postgres_user = os.getenv("POSTGRES_USER", "samirthapa")
        postgres_password = os.getenv("POSTGRES_PASSWORD", "")
        postgres_db = os.getenv("POSTGRES_DB", "soque")
        
        # Build PostgreSQL URL
        if postgres_password:
            return f"postgresql+asyncpg://{postgres_user}:{postgres_password}@{postgres_host}/{postgres_db}"
        else:
            return f"postgresql+asyncpg://{postgres_user}@{postgres_host}/{postgres_db}"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8080", "http://127.0.0.1:8080"]
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # Calendar/Events API
    CALENDARIFIC_API_KEY: Optional[str] = os.getenv("CALENDARIFIC_API_KEY", "SZHMPrQFIE1rQhveOFQDQ4mlQUb0I5hS")
    
    # Allowed hosts
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0", "*"]
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    AUTO_SYNC_DB: bool = True  # Auto-create/update tables in development (set False in production)
    
    # OAuth Settings
    FACEBOOK_APP_ID: str = "1516833029505388"
    FACEBOOK_APP_SECRET: str = "6e73a07d267788e4f4111ff078413340"
    FACEBOOK_GRAPH_VERSION: str = "v23.0"
    INSTAGRAM_APP_ID: str = ""
    INSTAGRAM_APP_SECRET: str = ""
    TWITTER_CLIENT_ID: str = "MFkzbVE0R0FMai0zUWZZbkpzdkg6MTpjaQ"
    TWITTER_CLIENT_SECRET: str = "hSv55UzQkV-Z-xKvNdR90w6gvGOEV8i82FduGoWqucLpkVK_Tr"
    OAUTH_BASE_REDIRECT_URI: str = "http://localhost:3000/social-accounts/callback"
    FRONTEND_URL: str = "http://localhost:3000"
    BACKEND_URL: str = "http://localhost:9000"  # Backend API URL for serving media files
    
    # AWS S3 Configuration
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET_NAME: Optional[str] = None
    USE_S3_FOR_MEDIA: bool = False  # Set to True to use S3 in production
    
    # Celery Configuration
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    CELERY_TASK_SERIALIZER: str = "json"
    CELERY_RESULT_SERIALIZER: str = "json"
    CELERY_ACCEPT_CONTENT: List[str] = ["json"]
    CELERY_TIMEZONE: str = "UTC"
    CELERY_ENABLE_UTC: bool = True
    
    
    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
