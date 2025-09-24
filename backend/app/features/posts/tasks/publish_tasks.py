"""Celery tasks for post publishing"""
from typing import Dict, Any
import asyncio
import logging

from app.core.celery_app import celery_app
from app.core.database import AsyncSessionLocal
# Import all models to ensure SQLAlchemy relationships are resolved
# This is critical for Celery workers which run in separate processes
from app.features.user.models.user import User
from app.features.organization.models.organization import Organization
from app.features.social_account.models.social_account import SocialAccount
from app.features.social_account.models.facebook_page import FacebookPage
from app.features.posts.models.post import Post, PostMedia, PlatformPost, PostStatus, PlatformPostStatus

from app.features.posts.repository.post_repository import PostRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.posts.services.post_service import PostService
from app.features.posts.services.post_publish_service import PostPublishService
from app.shared.media import get_media_service

logger = logging.getLogger(__name__)


@celery_app.task(name="publish_post_task")
def publish_post_task(post_id: int, user_id: int) -> Dict[str, Any]:
    """
    Background task to publish a post to all configured platforms.
    
    This is a thin wrapper that sets up the async context and calls the
    PostPublishService to handle the actual publishing logic.
    """
    try:
        # Run async code in sync context
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(_publish_post_async(post_id, user_id))


async def _publish_post_async(post_id: int, user_id: int) -> Dict[str, Any]:
    """
    Async implementation of publish post task.
    
    Sets up database session and services, then delegates to PostPublishService.
    """
    db = AsyncSessionLocal()
    post_repository = None
    
    try:
        # Initialize repositories
        post_repository = PostRepository(db)
        social_account_repository = SocialAccountRepository(db)
        facebook_page_repository = FacebookPageRepository(db)
        
        # Initialize services
        facebook_page_service = FacebookPageService(
            facebook_page_repository,
            social_account_repository
        )
        media_service = get_media_service()
        
        post_service = PostService(
            post_repository=post_repository,
            social_account_repository=social_account_repository,
            facebook_page_service=facebook_page_service,
            media_service=media_service
        )
        
        # Initialize publish service
        publish_service = PostPublishService(
            post_repository=post_repository,
            social_account_repository=social_account_repository,
            post_service=post_service
        )
        
        # Publish post to all platforms
        result = await publish_service.publish_post_to_all_platforms(post_id, user_id)
        
        # Notify via Redis Pub/Sub for SSE updates
        try:
            from app.core.redis_client import publish_post_update
            
            # Determine status from result
            status = result.get("status", "failed")
            if status == "published":
                status = "completed"
            elif status == "failed":
                status = "failed"
            else:
                status = "completed"  # Default to completed if we got here
            
            # Publish to Redis
            await publish_post_update(
                post_id=post_id,
                user_id=user_id,
                status=status,
                data={
                    "platform_results": result.get("platform_results", []),
                    "success_count": result.get("success_count", 0),
                    "error_count": result.get("error_count", 0),
                    "errors": result.get("errors", [])
                }
            )
        except Exception as e:
            logger.error(f"Failed to publish Redis notification: {e}", exc_info=True)
            # Don't fail the task if Redis notification fails
        
        return result
        
    except Exception as e:
        logger.error(
            f"Error in publish_post_task for post {post_id}: {str(e)}",
            exc_info=True
        )
        
        # Try to mark post as failed
        try:
            if post_repository is None:
                post_repository = PostRepository(db)
            
            post = await post_repository.get_post_by_id(db, post_id, user_id)
            if post:
                await post_repository.update_post(db, post, {
                    "status": PostStatus.FAILED
                })
                await db.commit()
        except Exception as update_error:
            logger.error(
                f"Failed to update post {post_id} status to failed: {update_error}"
            )
        
        # Notify via Redis Pub/Sub about failure
        try:
            from app.core.redis_client import publish_post_update
            await publish_post_update(
                post_id=post_id,
                user_id=user_id,
                status="failed",
                data={"error": str(e)}
            )
        except Exception as redis_error:
            logger.error(f"Failed to publish Redis failure notification: {redis_error}")
        
        return {
            "success": False,
            "error": f"Failed to publish post: {str(e)}",
            "post_id": post_id
        }
    
    finally:
        await db.close()

