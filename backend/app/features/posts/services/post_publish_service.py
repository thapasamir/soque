"""Service for publishing posts to social media platforms"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from app.features.posts.models.post import Post, PostStatus, PlatformPostStatus
from app.features.posts.repository.post_repository import PostRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.posts.services.post_service import PostService
from app.shared.exceptions import ServiceException

logger = logging.getLogger(__name__)


class PostPublishService:
    """Service for orchestrating post publishing to multiple platforms"""
    
    def __init__(
        self,
        post_repository: PostRepository,
        social_account_repository: SocialAccountRepository,
        post_service: PostService
    ):
        self.post_repository = post_repository
        self.social_account_repository = social_account_repository
        self.post_service = post_service
    
    async def publish_post_to_all_platforms(
        self,
        post_id: int,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Publish a post to all configured platforms.
        
        Args:
            post_id: ID of the post to publish
            user_id: ID of the user owning the post
            
        Returns:
            Dict with publishing results including success_count, error_count, etc.
        """
        # Get and validate post
        post = await self.post_repository.get_post_by_id(
            self.post_repository.db, post_id, user_id
        )
        if not post:
            raise ServiceException("Post not found", 404)
        
        # Validate post can be published
        validation_error = self._validate_post_for_publishing(post)
        if validation_error:
            await self._mark_post_as_failed(post, validation_error)
            return {
                "success": False,
                "error": validation_error,
                "post_id": post_id
            }
        
        # Update post status to publishing
        await self._update_post_status(post, PostStatus.PUBLISHING)
        
        logger.info(
            f"Starting to publish post {post_id} to {len(post.platform_posts)} platform(s)"
        )
        
        # Publish to each platform
        platform_results = []
        success_count = 0
        error_count = 0
        errors = []
        
        for platform_post in post.platform_posts:
            result = await self._publish_to_platform(post, platform_post)
            platform_results.append(result)
            
            if result["success"]:
                success_count += 1
                logger.info(
                    f"Successfully published post {post_id} to {platform_post.platform}"
                )
            else:
                error_count += 1
                error_msg = result.get("error_message", "Unknown error")
                # Format error with platform name for consistency
                formatted_error = f"{platform_post.platform}: {error_msg}"
                errors.append(formatted_error)
                logger.warning(
                    f"Failed to publish post {post_id} to {platform_post.platform}: {error_msg}"
                )
        
        # Update final post status
        final_status = PostStatus.PUBLISHED if success_count > 0 else PostStatus.FAILED
        await self._update_post_final_status(post, final_status, success_count > 0)
        
        logger.info(
            f"Completed publishing post {post_id}: {success_count} succeeded, "
            f"{error_count} failed. Final status: {final_status.value}"
        )
        
        return {
            "success": True,
            "post_id": post_id,
            "status": final_status.value,
            "platform_results": platform_results,
            "success_count": success_count,
            "error_count": error_count,
            "errors": errors
        }
    
    def _validate_post_for_publishing(self, post: Post) -> Optional[str]:
        """Validate that post can be published. Returns error message if invalid."""
        if post.status == PostStatus.PUBLISHED:
            return "Post already published"
        
        if not post.platform_posts or len(post.platform_posts) == 0:
            return "No platforms selected"
        
        return None
    
    async def _mark_post_as_failed(self, post: Post, error_message: str) -> None:
        """Mark post as failed with error message"""
        try:
            await self.post_repository.update_post(
                self.post_repository.db,
                post,
                {"status": PostStatus.FAILED}
            )
            await self.post_repository.db.commit()
            logger.info(f"Marked post {post.id} as failed: {error_message}")
        except Exception as e:
            logger.error(
                f"Failed to mark post {post.id} as failed: {e}",
                exc_info=True
            )
            # Re-raise to ensure caller knows update failed
            raise
    
    async def _update_post_status(self, post: Post, status: PostStatus) -> None:
        """Update post status"""
        try:
            await self.post_repository.update_post(
                self.post_repository.db,
                post,
                {"status": status}
            )
            await self.post_repository.db.commit()
            logger.debug(f"Updated post {post.id} status to {status.value}")
        except Exception as e:
            logger.error(
                f"Failed to update post {post.id} status to {status.value}: {e}",
                exc_info=True
            )
            raise
    
    async def _update_post_final_status(
        self,
        post: Post,
        status: PostStatus,
        is_success: bool
    ) -> None:
        """Update post with final status after publishing"""
        update_data = {"status": status}
        
        if is_success:
            update_data["published_at"] = datetime.utcnow()
        else:
            update_data["published_at"] = None
        
        try:
            await self.post_repository.update_post(
                self.post_repository.db,
                post,
                update_data
            )
            await self.post_repository.db.commit()
        except Exception as e:
            logger.error(f"Failed to update post {post.id} final status: {e}")
            raise
    
    async def _publish_to_platform(
        self,
        post: Post,
        platform_post
    ) -> Dict[str, Any]:
        """
        Publish post to a single platform.
        
        Returns:
            Dict with success, platform, message, platform_post_id, and error_message
        """
        try:
            # Get social account
            social_account = await self.social_account_repository.find_by_id(
                self.post_repository.db,
                platform_post.social_account_id
            )
            
            if not social_account:
                error_msg = f"Social account not found for {platform_post.platform}"
                await self._mark_platform_post_as_failed(platform_post, error_msg)
                return {
                    "success": False,
                    "platform": platform_post.platform,
                    "message": error_msg,
                    "error_message": error_msg
                }
            
            # Publish to platform using PostService's internal method
            result = await self.post_service._publish_to_platform(
                post,
                social_account,
                platform_post
            )
            
            if result["success"]:
                # Update platform post with success
                await self._mark_platform_post_as_success(
                    platform_post,
                    result.get("platform_post_id"),
                    result.get("published_at")
                )
                return {
                    "success": True,
                    "platform": platform_post.platform,
                    "message": result.get("message", "Published successfully"),
                    "platform_post_id": result.get("platform_post_id")
                }
            else:
                # Update platform post with error
                error_msg = result.get("message", "Unknown error")
                await self._mark_platform_post_as_failed(platform_post, error_msg)
                return {
                    "success": False,
                    "platform": platform_post.platform,
                    "message": error_msg,
                    "error_message": error_msg
                }
                
        except Exception as e:
            error_msg = f"Failed to publish to {platform_post.platform}: {str(e)}"
            logger.error(
                f"Error publishing to {platform_post.platform}: {str(e)}",
                exc_info=True
            )
            
            await self._mark_platform_post_as_failed(platform_post, str(e))
            
            return {
                "success": False,
                "platform": platform_post.platform,
                "message": error_msg,
                "error_message": str(e)
            }
    
    async def _mark_platform_post_as_success(
        self,
        platform_post,
        platform_post_id: Optional[str],
        published_at: Optional[datetime]
    ) -> None:
        """Mark platform post as successfully published"""
        try:
            await self.post_repository.update_platform_post(
                self.post_repository.db,
                platform_post,
                {
                    "status": PlatformPostStatus.PUBLISHED,
                    "platform_post_id": platform_post_id,
                    "published_at": published_at or datetime.utcnow(),
                    "error_message": None  # Clear any previous error
                }
            )
            await self.post_repository.db.commit()
            logger.debug(
                f"Marked platform post {platform_post.id} ({platform_post.platform}) "
                f"as published with platform_post_id: {platform_post_id}"
            )
        except Exception as e:
            logger.error(
                f"Failed to update platform post {platform_post.id} status: {e}",
                exc_info=True
            )
            # Re-raise to ensure caller knows update failed
            raise
    
    async def _mark_platform_post_as_failed(
        self,
        platform_post,
        error_message: str
    ) -> None:
        """Mark platform post as failed with error message"""
        try:
            await self.post_repository.update_platform_post(
                self.post_repository.db,
                platform_post,
                {
                    "status": PlatformPostStatus.FAILED,
                    "error_message": error_message
                }
            )
            await self.post_repository.db.commit()
            logger.debug(
                f"Marked platform post {platform_post.id} ({platform_post.platform}) "
                f"as failed: {error_message}"
            )
        except Exception as e:
            logger.error(
                f"Failed to update platform post {platform_post.id} status: {e}",
                exc_info=True
            )
            # Don't re-raise here - we want to continue publishing to other platforms
            # even if one status update fails

