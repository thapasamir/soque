from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.api import api_router
from app.middleware.error_handler import ErrorHandlerMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events - startup and shutdown."""
    # Startup
    try:
        import greenlet
        greenlet.getcurrent()
    except ImportError:
        pass
    
    await init_db()
    
    # Start Redis subscriber for SSE notifications
    from app.core.sse_manager import redis_subscriber
    import asyncio
    
    subscriber_task = asyncio.create_task(redis_subscriber.listen())
    
    yield
    
    # Shutdown
    redis_subscriber._running = False
    await redis_subscriber.disconnect()
    
    if not subscriber_task.done():
        subscriber_task.cancel()
        try:
            await subscriber_task
        except asyncio.CancelledError:
            pass
    
    from app.core.redis_client import close_redis_client
    await close_redis_client()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-driven social media autopilot API",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# ============================================================================
# MIDDLEWARE (order matters - first added runs last)
# ============================================================================

# 1. Error Handler - MUST be first so it wraps everything and catches all errors
app.add_middleware(ErrorHandlerMiddleware)

# 2. CORS - Handle cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://localhost:3000",
        "http://127.0.0.1:3000", 
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "https://localhost:3001",
        "https://127.0.0.1:3001",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ] + ([str(origin) for origin in settings.BACKEND_CORS_ORIGINS] if settings.BACKEND_CORS_ORIGINS else []),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 3. Trusted Hosts - Only in production
if settings.ENVIRONMENT == "production" and settings.ALLOWED_HOSTS:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS,
    )

# ============================================================================
# ROUTES
# ============================================================================

app.include_router(api_router, prefix=settings.API_V1_STR)

# Static files for uploads
uploads_dir = "uploads"
if os.path.exists(uploads_dir):
    app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
    app.mount("/api/v1/uploads", StaticFiles(directory=uploads_dir), name="uploads-api")


# ============================================================================
# HEALTH & ROOT ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """API root endpoint."""
    return {"message": "Soque API", "version": settings.VERSION}


@app.get("/health")
async def health_check():
    """Health check endpoint for load balancers and monitoring."""
    return {"status": "healthy"}
