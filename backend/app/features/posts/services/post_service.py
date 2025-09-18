from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
import os

from app.features.posts.repository.post_repository import PostRepository
from app.features.posts.services.facebook_publish_service import FacebookPublishService
from app.features.posts.services.instagram_publish_service import InstagramPublishService
from app.features.posts.services.twitter_publish_service import TwitterPublishService
from app.shared.media import BaseMediaService
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.posts.models.post import Post, PostStatus, PlatformPostStatus, MediaType
from app.features.posts.dto.request import CreatePostRequest, UpdatePostRequest, PostQueryParams
from app.features.posts.dto.response import (
    PostResponse, PostListResponse, PostPublishResponse, PostStatsResponse,
    MediaResponse, PlatformPostResponse, BulkCreateResponse
)
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.models.social_account import SocialPlatform
from app.shared.exceptions import ServiceException
from app.core.transaction import multi_repo_transaction


class PostService:
    """Main service for post management and publishing"""
    
    def __init__(self, post_repository: PostRepository, social_account_repository: SocialAccountRepository, facebook_page_service: FacebookPageService, media_service: BaseMediaService):
        self.post_repository = post_repository
        self.social_account_repository = social_account_repository
        self.facebook_page_service = facebook_page_service
        self.media_service = media_service
        self.facebook_service = FacebookPublishService()
        self.instagram_service = InstagramPublishService()
        self.twitter_service = TwitterPublishService()
    
    async def create_post(self, user_id: int, request: CreatePostRequest) -> PostResponse:
        """Create a new post with full functionality and rollback handling"""
        try:
            # Validate social accounts ONLY if platforms are provided
            if request.platforms:
                await self._validate_user_social_accounts(user_id, request.platforms)
            
            # Use transaction manager for automatic rollback on failure
            async with multi_repo_transaction(self.post_repository.db) as tx_manager:
                # Create post record
                post_data = {
                    "user_id": user_id,
                    "organization_id": request.organization_id,  # Optional organization
                    "title": request.title,
                    "content": request.content,
                    "caption": request.caption,
                    "hashtags": request.hashtags or [],
                    "scheduled_at": request.scheduled_at,
                    "status": PostStatus.SCHEDULED if request.scheduled_at else PostStatus.DRAFT
                }
                
                # Create post using transaction session
                from app.features.posts.models.post import Post
                post = Post(**post_data)
                tx_manager.db.add(post)
                await tx_manager.db.flush()  # Get ID without committing
                
                # Add media files if provided (using repository)
                if request.media_files:
                    await self.post_repository.create_post_media_batch(tx_manager.db, post.id, request.media_files)
                
                # Create platform posts ONLY if platforms are provided (optional)
                if request.platforms:
                    await self.post_repository.create_platform_posts_for_post(tx_manager.db, post.id, request.platforms)
                
                # Get the complete post with relationships
                await tx_manager.db.refresh(post)
                created_post = await self._get_post_with_relationships(tx_manager.db, post.id, user_id)
                
            if not request.scheduled_at:
                print(f"Post {created_post.id} created successfully. Publishing temporarily disabled.")
            
            return self._to_post_response(created_post)
            
        except ServiceException:
            raise
        except Exception as e:
            raise ServiceException(f"Failed to create post: {str(e)}", 500)
    
    async def get_user_posts(self, user_id: int, params: PostQueryParams) -> PostListResponse:
        """Get paginated user posts"""
        posts, total = await self.post_repository.get_user_posts(self.post_repository.db, user_id, params)
        
        post_responses = [self._to_post_response(post) for post in posts]
        total_pages = (total + params.limit - 1) // params.limit
        
        return PostListResponse(
            posts=post_responses,
            total=total,
            page=params.page,
            limit=params.limit,
            total_pages=total_pages
        )
    
    async def get_post(self, post_id: int, user_id: int) -> PostResponse:
        """Get single post by ID"""
        post = await self.post_repository.get_post_by_id(self.post_repository.db, post_id, user_id)
        if not post:
            raise ServiceException("Post not found", 404)
        
        return self._to_post_response(post)
    
    async def get_post_by_id(self, post_id: int, user_id: int) -> PostResponse:
        """Get single post by ID (alias for get_post)"""
        return await self.get_post(post_id, user_id)
    
    async def update_post(self, post_id: int, user_id: int, request: UpdatePostRequest) -> PostResponse:
        """Update existing post"""
        post = await self.post_repository.get_post_by_id(self.post_repository.db, post_id, user_id)
        if not post:
            raise ServiceException("Post not found", 404)
        
        # Don't allow updating published posts
        if post.status == PostStatus.PUBLISHED:
            raise ServiceException("Cannot update published posts", 400)
        
        # Prepare update data
        update_data = {}
        if request.title is not None:
            update_data["title"] = request.title
        if request.content is not None:
            update_data["content"] = request.content
        if request.caption is not None:
            update_data["caption"] = request.caption
        if request.hashtags is not None:
            update_data["hashtags"] = request.hashtags
        if request.scheduled_at is not None:
            update_data["scheduled_at"] = request.scheduled_at
            update_data["status"] = PostStatus.SCHEDULED if request.scheduled_at else PostStatus.DRAFT
        
        # Update basic post fields first
        updated_post = await self.post_repository.update_post(self.post_repository.db, post, update_data)
        
        # Handle platforms update if provided
        if request.platforms is not None:
            # If platforms list is provided, validate only if it's not empty
            if request.platforms:
                # Validate user owns all social accounts and Facebook pages
                await self._validate_user_social_accounts(user_id, request.platforms)
            
            # Delete existing platform posts
            await self.post_repository.delete_platform_posts_by_post_id(self.post_repository.db, post_id)
            
            # Create new platform posts only if list is not empty
            if request.platforms:
                platform_posts_data = []
                for platform_target in request.platforms:
                    account_id = platform_target.platform_config.account_id
                    # Serialize platform_config to JSON for storage
                    platform_config_json = platform_target.platform_config.dict()
                    
                    if platform_target.platform == "facebook" and platform_target.platform_config.type == "facebook":
                        # Create separate platform post for each Facebook page
                        # Each PlatformPost gets its own config with just that one page_id
                        for page_id in platform_target.platform_config.page_ids:
                            # Create config for this specific page
                            page_specific_config = {
                                "type": "facebook",
                                "account_id": account_id,
                                "page_ids": [page_id]  # Single page for this PlatformPost
                            }
                            platform_posts_data.append({
                                "post_id": post_id,
                                "platform": platform_target.platform,
                                "platform_config": page_specific_config,
                                "social_account_id": account_id,
                                "status": PlatformPostStatus.PENDING
                            })
                    else:
                        # Instagram or other platforms
                        platform_posts_data.append({
                            "post_id": post_id,
                            "platform": platform_target.platform,
                            "platform_config": platform_config_json,
                            "social_account_id": account_id,
                            "status": PlatformPostStatus.PENDING
                        })
                
                await self.post_repository.create_platform_posts_batch(self.post_repository.db, platform_posts_data)
            # If empty list provided, platforms are already deleted above, so nothing to add
        
        # Handle media files update if provided
        if request.media_files is not None:
            # Delete existing media
            await self.post_repository.delete_media_by_post_id(self.post_repository.db, post_id)
            
            # Add new media files
            if request.media_files:
                media_data = []
                for idx, media_file in enumerate(request.media_files):
                    media_data.append({
                        "media_type": MediaType.VIDEO if media_file.media_type == "video" else MediaType.IMAGE,
                        "file_url": media_file.file_url,
                        "file_name": media_file.file_name,
                        "file_size": media_file.file_size,
                        "mime_type": media_file.mime_type,
                        "order_index": idx,
                    })
                await self.post_repository.add_media_to_post(self.post_repository.db, post_id, media_data)
        
        # Commit the transaction
        await self.post_repository.db.commit()
        
        # Reload post with updated relationships
        updated_post = await self.post_repository.get_post_by_id(self.post_repository.db, post_id, user_id)
        return self._to_post_response(updated_post)
    
    async def publish_post(self, post_id: int, user_id: int) -> PostPublishResponse:
        """
        Queue a post for publishing to all configured platforms.
        
        Returns immediately with task_id. Actual publishing happens in background.
        
        Can be used to retry failed posts by calling this endpoint again.
        """
        post = await self.post_repository.get_post_by_id(self.post_repository.db, post_id, user_id)
        if not post:
            raise ServiceException("Post not found", 404)
        
        # Allow publishing if status is DRAFT, SCHEDULED, FAILED, or CANCELLED
        # Don't allow if already PUBLISHED or currently PUBLISHING
        if post.status == PostStatus.PUBLISHED:
            raise ServiceException("Post already published", 400)
        
        if post.status == PostStatus.PUBLISHING:
            raise ServiceException("Post is currently being published. Please wait for it to complete.", 400)
        
        # Validate that at least one platform is selected
        if not post.platform_posts or len(post.platform_posts) == 0:
            raise ServiceException("Cannot publish post: No platforms selected. Please add at least one platform before publishing.", 400)
        
        # Check if this is a retry of a failed post
        is_retry = post.status == PostStatus.FAILED
        
        # If post was previously failed, reset platform post statuses to pending for retry
        if is_retry:
            for platform_post in post.platform_posts:
                if platform_post.status == PlatformPostStatus.FAILED:
                    await self.post_repository.update_platform_post(
                        self.post_repository.db, 
                        platform_post, 
                        {"status": PlatformPostStatus.PENDING, "error_message": None}
                    )
        
        # Update post status to publishing
        post = await self.post_repository.update_post(self.post_repository.db, post, {
            "status": PostStatus.PUBLISHING
        })
        await self.post_repository.db.commit()
        
        # Queue background task (lazy import to avoid circular dependency)
        from app.features.posts.tasks.publish_tasks import publish_post_task
        task = publish_post_task.delay(post_id, user_id)
        task_id = task.id
        
        # Return immediately with task info
        message = "Post publishing queued."
        if is_retry:
            message = "Retrying failed post."
        
        return PostPublishResponse(
            post_id=post_id,
            status="publishing",
            task_id=task_id,
            platform_results=[],
            success_count=0,
            error_count=0,
            errors=[],
            message=message
        )
    
    async def delete_post(self, post_id: int, user_id: int) -> bool:
        """Delete a post"""
        post = await self.post_repository.get_post_by_id(self.post_repository.db, post_id, user_id)
        if not post:
            raise ServiceException("Post not found", 404)
        
        await self.post_repository.delete_post(self.post_repository.db, post)
        # Commit the deletion
        await self.post_repository.db.commit()
        return True
    
    async def get_post_stats(self, user_id: int, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None, platform: Optional[str] = None) -> PostStatsResponse:
        """Get user's post statistics with optional date filtering"""
        from datetime import datetime
        
        stats = await self.post_repository.get_user_post_stats(
            self.post_repository.db, 
            user_id,
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )
        
        return PostStatsResponse(
            total_posts=stats.get('total', 0),
            draft_posts=stats.get('draft', 0),
            scheduled_posts=stats.get('scheduled', 0),
            published_posts=stats.get('published', 0),
            failed_posts=stats.get('failed', 0),
            daily_stats=stats.get('daily_stats', []),
            platform_stats=stats.get('platform_stats', {})
        )
    
    async def get_user_post_stats(self, user_id: int) -> PostStatsResponse:
        """Get user's post statistics (alias for get_post_stats)"""
        return await self.get_post_stats(user_id)
    
    async def _validate_user_social_accounts(self, user_id: int, platforms: List) -> None:
        """Validate that user owns all specified social accounts and Facebook pages"""
        for platform_target in platforms:
            account_id = platform_target.platform_config.account_id
            # Validate social account using the same database session
            account = await self._get_social_account_by_id(account_id)
            
            if not account or account.user_id != user_id:
                raise ServiceException(f"Social account {account_id} not found or access denied", 403)
            
            # Validate Facebook pages if specified
            if platform_target.platform == "facebook" and platform_target.platform_config.type == "facebook":
                facebook_config = platform_target.platform_config
                # Use our own database session for consistency to avoid greenlet issues
                await self._validate_facebook_pages_access(
                    user_id, facebook_config.page_ids
                )
    
    async def _validate_user_social_accounts_with_session(self, session, user_id: int, platforms: List) -> None:
        """Validate that user owns all specified social accounts using shared session"""
        for platform_target in platforms:
            account_id = platform_target.platform_config.account_id
            # Validate social account ownership using shared session
            account = await self.social_account_repository.find_by_id(session, account_id)
            
            if not account or account.user_id != user_id:
                raise ServiceException(f"Social account {account_id} not found or access denied", 403)
            
            # Validate Facebook pages if specified (using same session)
            if platform_target.platform == "facebook" and platform_target.platform_config.type == "facebook":
                facebook_config = platform_target.platform_config
                await self._validate_facebook_pages_access_with_session(
                    session, user_id, facebook_config.page_ids
                )
    
    async def _validate_facebook_pages_access(self, user_id: int, page_ids: List[str]) -> None:
        """Validate that user has access to specified Facebook pages"""
        # Use the facebook_page_service to get user's pages
        user_pages = await self.facebook_page_service.get_user_facebook_pages(self.post_repository.db, user_id)
        user_page_dict = {p.page_id: p for p in user_pages}
        
        # Validate each requested page
        for page_id in page_ids:
            if page_id not in user_page_dict:
                raise ServiceException(f"Access denied to Facebook page: {page_id}", 403)
            
            page = user_page_dict[page_id]
            if not page.is_active:
                raise ServiceException(f"Facebook page is not active: {page_id}", 400)

    async def _validate_facebook_pages_access_with_session(self, session, user_id: int, page_ids: List[str]) -> None:
        """Validate that user has access to specified Facebook pages using repository"""
        # Use the facebook_page_service instead of writing raw queries in service
        user_pages = await self.facebook_page_service.get_user_facebook_pages(session, user_id)
        user_page_dict = {p.page_id: p for p in user_pages}
        
        # Validate each requested page
        for page_id in page_ids:
            if page_id not in user_page_dict:
                raise ServiceException(f"Access denied to Facebook page: {page_id}", 403)
            
            page = user_page_dict[page_id]
            if not page.is_active:
                raise ServiceException(f"Facebook page is not active: {page_id}", 400)
    
    async def _get_social_account_by_id(self, account_id: int):
        """Get social account by ID using the same database session"""
        # Use the social_account_repository with consistent session pattern
        return await self.social_account_repository.find_by_id(self.post_repository.db, account_id)

    async def _get_post_with_relationships(self, session, post_id: int, user_id: int):
        """Get post with all relationships loaded using repository"""
        # Use repository method instead of writing queries in service
        return await self.post_repository.get_post_by_id(session, post_id, user_id)
    
    async def _create_post_with_all_data(self, post_data: Dict[str, Any], request: CreatePostRequest) -> Post:
        """Create post with all related data in minimal database operations"""
        from app.features.posts.models.post import PostMedia, PlatformPost
        
        # Create post
        post = Post(**post_data)
        self.post_repository.db.add(post)
        await self.post_repository.db.flush()  # Get the ID without committing
        
        # Add media files if provided
        if request.media_files:
            for idx, media_file in enumerate(request.media_files):
                media = PostMedia(
                    post_id=post.id,
                    media_type=MediaType.VIDEO if media_file.media_type == "video" else MediaType.IMAGE,
                    file_url=media_file.file_url,
                    file_name=media_file.file_name,
                    file_size=media_file.file_size,
                    mime_type=media_file.mime_type,
                    order_index=idx
                )
                self.post_repository.db.add(media)
        
        # Create platform posts
        for platform_target in request.platforms:
            account_id = platform_target.platform_config.account_id
            # Serialize platform_config to JSON for storage
            platform_config_json = platform_target.platform_config.dict()
            
            if platform_target.platform == "facebook" and platform_target.platform_config.type == "facebook":
                # Create separate platform post for each Facebook page
                # Each PlatformPost gets its own config with just that one page_id
                for page_id in platform_target.platform_config.page_ids:
                    # Create config for this specific page
                    page_specific_config = {
                        "type": "facebook",
                        "account_id": account_id,
                        "page_ids": [page_id]  # Single page for this PlatformPost
                    }
                    platform_post = PlatformPost(
                        post_id=post.id,
                        platform_config=page_specific_config,
                        social_account_id=account_id,
                        platform=platform_target.platform.lower(),  # Normalize to lowercase
                        status=PlatformPostStatus.PENDING
                    )
                    self.post_repository.db.add(platform_post)
            else:
                # Single platform post for non-Facebook platforms (Instagram, etc.)
                platform_post = PlatformPost(
                    post_id=post.id,
                    platform_config=platform_config_json,
                    social_account_id=account_id,
                    platform=platform_target.platform.lower(),  # Normalize to lowercase
                    status=PlatformPostStatus.PENDING
                )
                self.post_repository.db.add(platform_post)
        
        # Single commit for everything
        await self.post_repository.db.commit()
        await self.post_repository.db.refresh(post)
        return post
    
    async def _publish_to_platform(self, post: Post, social_account, platform_post) -> Dict[str, Any]:
        """Publish post to specific platform"""
        try:
            # Get full URLs and media info for media files using MediaService helper
            media_info = [
                {
                    "url": self.media_service.get_full_media_url(media.file_url),
                    "filename": media.file_name or os.path.basename(media.file_url.split('?')[0]) or f'media_{idx}.jpg',
                    "media": media
                }
                for idx, media in enumerate(post.media)
                if media.file_url
            ]
            media_urls = [info["url"] for info in media_info]
            
            if social_account.platform == SocialPlatform.FACEBOOK:
                # Get Facebook page ID from platform_config
                platform_config = platform_post.platform_config
                if platform_config.get("type") != "facebook" or not platform_config.get("page_ids"):
                    return {
                        "success": False,
                        "message": "Facebook page ID is required for Facebook posts"
                    }
                # Get the first page_id (each PlatformPost has one page)
                facebook_page_id = platform_config["page_ids"][0]
                
                # Pass URLs and media info to Facebook service - it will download and upload directly
                return await self.facebook_service.publish_to_facebook(
                    social_account,
                    post.content,
                    facebook_page_id,
                    media_urls=media_urls if media_urls else None,
                    media_paths=None,
                    hashtags=post.hashtags,
                    media_service=self.media_service,
                    media_info=media_info if media_info else None
                )
            elif social_account.platform == SocialPlatform.INSTAGRAM:
                # Instagram requires at least one media file
                if not media_urls:
                    return {
                        "success": False,
                        "message": "Instagram posts require media (image or video)"
                    }
                
                return await self.instagram_service.publish_to_instagram(
                    social_account,
                    post.caption or post.content,
                    media_urls[0],  # Instagram supports single media per post
                    post.hashtags
                )
            elif social_account.platform == SocialPlatform.TWITTER:
                # Twitter supports text + up to 4 media files
                # Combine title and content for Twitter
                return await self.twitter_service.publish_to_twitter(
                    social_account,
                    post.content,
                    media_urls=media_urls if media_urls else None,
                    media_paths=None,
                    hashtags=post.hashtags,
                    media_service=self.media_service,
                    media_info=media_info if media_info else None,
                    title=post.title
                )
            else:
                return {
                    "success": False,
                    "message": f"Platform {social_account.platform.value} not supported yet"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }
    
    async def _update_platform_post_error(self, platform_post_id: int, error_message: str) -> None:
        """Update platform post with error"""
        platform_post = await self.post_repository.get_platform_post_by_id(self.post_repository.db, platform_post_id)
        if platform_post:
            await self.post_repository.update_platform_post(self.post_repository.db, platform_post, {
                "status": PlatformPostStatus.FAILED,
                "error_message": error_message
            })
    
    def _to_post_response(self, post: Post) -> PostResponse:
        """Convert Post model to response DTO"""
        media_responses = []
        if post.media:
            for media in post.media:
                media_responses.append(MediaResponse(
                    id=media.id,
                    media_type=media.media_type.value,
                    file_url=media.file_url,
                    file_name=media.file_name,
                    file_size=media.file_size,
                    mime_type=media.mime_type,
                    order_index=media.order_index
                ))
        
        platform_post_responses = []
        if post.platform_posts:
            for platform_post in post.platform_posts:
                # Extract facebook_page_id from platform_config if it's a Facebook post
                facebook_page_id = None
                platform_config = platform_post.platform_config if platform_post.platform_config else None
                if platform_post.platform == "facebook" and platform_config:
                    config = platform_config
                    if config.get("type") == "facebook" and config.get("page_ids"):
                        facebook_page_id = config["page_ids"][0]  # Each PlatformPost has one page
                
                platform_post_responses.append(PlatformPostResponse(
                    id=platform_post.id,
                    platform=platform_post.platform,
                    social_account_id=platform_post.social_account_id,
                    platform_post_id=platform_post.platform_post_id,
                    status=platform_post.status.value,
                    error_message=platform_post.error_message,
                    published_at=platform_post.published_at,
                    facebook_page_id=facebook_page_id,
                    platform_config=platform_config
                ))
        
        return PostResponse(
            id=post.id,
            user_id=post.user_id,
            title=post.title,
            content=post.content,
            caption=post.caption,
            hashtags=post.hashtags or [],
            status=post.status.value,
            scheduled_at=post.scheduled_at,
            published_at=post.published_at,
            created_at=post.created_at,
            updated_at=post.updated_at,
            media=media_responses,
            platform_posts=platform_post_responses
        )
