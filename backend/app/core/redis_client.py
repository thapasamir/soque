"""Redis client for publishing messages"""
import asyncio
import redis.asyncio as aioredis
import json
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

# Global Redis client instance
_redis_client: Optional[aioredis.Redis] = None
_connection_lock = asyncio.Lock()


async def get_redis_client() -> aioredis.Redis:
    """
    Get or create Redis client instance with connection pooling.
    
    Returns:
        Redis client instance
    """
    global _redis_client
    
    # Double-check locking pattern for thread safety
    if _redis_client is None:
        async with _connection_lock:
            if _redis_client is None:
                try:
                    _redis_client = aioredis.from_url(
                        settings.CELERY_BROKER_URL,
                        decode_responses=True,
                        socket_connect_timeout=5,
                        socket_keepalive=True,
                        health_check_interval=30
                    )
                    # Test connection
                    await _redis_client.ping()
                    logger.info("Redis client connected successfully")
                except Exception as e:
                    logger.error(f"Failed to connect to Redis: {e}", exc_info=True)
                    _redis_client = None
                    raise
    
    return _redis_client


async def publish_post_update(
    post_id: int,
    user_id: int,
    status: str,
    data: Optional[dict] = None,
    max_retries: int = 3
) -> bool:
    """
    Publish post update to Redis channel with retry logic.
    
    This is called by Celery tasks to notify FastAPI about post status changes.
    
    Args:
        post_id: Post ID
        user_id: User ID
        status: Status ('completed', 'failed', 'publishing')
        data: Additional data (platform_results, errors, etc.)
        max_retries: Maximum number of retry attempts
        
    Returns:
        True if published successfully, False otherwise
    """
    import asyncio
    
    channel = f"post:{post_id}:update"
    message = {
        "user_id": user_id,
        "post_id": post_id,
        "status": status,
        "data": data or {}
    }
    message_json = json.dumps(message)
    
    for attempt in range(max_retries):
        try:
            redis_client = await get_redis_client()
            subscribers = await redis_client.publish(channel, message_json)
            
            logger.debug(
                f"Published post update to Redis: post {post_id}, user {user_id}, "
                f"status {status}, subscribers: {subscribers}"
            )
            return True
            
        except redis.asyncio.ConnectionError as e:
            logger.warning(
                f"Redis connection error (attempt {attempt + 1}/{max_retries}): {e}"
            )
            if attempt < max_retries - 1:
                await asyncio.sleep(0.5 * (attempt + 1))  # Exponential backoff
                # Reset client to force reconnection
                global _redis_client
                _redis_client = None
            else:
                logger.error(f"Failed to publish to Redis after {max_retries} attempts")
                return False
                
        except Exception as e:
            logger.error(
                f"Failed to publish to Redis: {e}",
                exc_info=True
            )
            return False
    
    return False


async def close_redis_client():
    """Close Redis client connection"""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
        logger.info("Redis client disconnected")

