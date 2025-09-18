from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import and_, or_, desc, asc, func
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.posts.models.post import Post, PostMedia, PlatformPost, PostStatus, MediaType, PlatformPostStatus
from app.features.posts.dto.request import PostQueryParams


class PostRepository:
    """
    Repository for Post database operations.
    
    Note: This repository does NOT handle transactions (commit/rollback).
    Transaction management should be handled at the service layer.
    All methods accept a database session as a parameter for consistency.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_post(self, db: AsyncSession, post_data: Dict[str, Any]) -> Post:
        """
        Create a new post (pure data operation).
        
        Args:
            db: Database session
            post_data: Post data dictionary
            
        Returns:
            Created post object
        """
        post = Post(**post_data)
        db.add(post)
        await db.flush()
        await db.refresh(post)
        return post
    
    async def get_post_by_id(self, db: AsyncSession, post_id: int, user_id: Optional[int] = None) -> Optional[Post]:
        """Get post by ID with optional user verification"""
        from sqlalchemy import select
        
        query = select(Post).options(
            selectinload(Post.media),
            selectinload(Post.platform_posts)
        ).where(Post.id == post_id)
        
        if user_id:
            query = query.where(Post.user_id == user_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_user_posts(
        self, 
        db: AsyncSession,
        user_id: int, 
        params: PostQueryParams
    ) -> tuple[List[Post], int]:
        """Get paginated user posts with filters"""
        from sqlalchemy import select
        
        # Base query
        query = select(Post).options(
            selectinload(Post.media),
            selectinload(Post.platform_posts)
        ).where(Post.user_id == user_id)
        
        # Apply filters
        if params.status:
            query = query.where(Post.status == PostStatus(params.status))
        
        if params.scheduled_from:
            query = query.where(Post.scheduled_at >= params.scheduled_from)
        
        if params.scheduled_to:
            query = query.where(Post.scheduled_at <= params.scheduled_to)
        
        if params.search:
            search_term = f"%{params.search}%"
            query = query.where(
                or_(
                    Post.title.ilike(search_term),
                    Post.content.ilike(search_term),
                    Post.caption.ilike(search_term)
                )
            )
        
        # Count total records
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination and ordering
        query = query.order_by(desc(Post.created_at))
        query = query.offset((params.page - 1) * params.limit).limit(params.limit)
        
        result = await db.execute(query)
        posts = result.scalars().all()
        
        return list(posts), total
    
    async def update_post(self, db: AsyncSession, post: Post, update_data: Dict[str, Any]) -> Post:
        """Update a post (pure data operation)"""
        from sqlalchemy import select
        
        for key, value in update_data.items():
            setattr(post, key, value)
        
        post.updated_at = datetime.utcnow()
        await db.flush()
        
        # Reload post with relationships
        query = select(Post).options(
            selectinload(Post.media),
            selectinload(Post.platform_posts)
        ).where(Post.id == post.id)
        
        result = await db.execute(query)
        return result.scalar_one()
    
    async def delete_post(self, db: AsyncSession, post: Post) -> None:
        """Delete a post (pure data operation)"""
        from sqlalchemy import delete
        
        # Delete related platform posts first (cascade should handle this, but being explicit)
        await db.execute(delete(PlatformPost).where(PlatformPost.post_id == post.id))
        
        # Delete related media first (cascade should handle this, but being explicit)
        await db.execute(delete(PostMedia).where(PostMedia.post_id == post.id))
        
        # Delete the post
        await db.delete(post)
        await db.flush()
    
    async def add_media_to_post(self, db: AsyncSession, post_id: int, media_data: List[Dict[str, Any]]) -> List[PostMedia]:
        """Add media files to a post (pure data operation)"""
        media_objects = []
        for media_info in media_data:
            # Filter out fields that don't exist in PostMedia model (like file_id)
            valid_fields = {
                'media_type', 'file_url', 'file_name', 'file_size', 
                'mime_type', 'order_index'
            }
            filtered_media_info = {k: v for k, v in media_info.items() if k in valid_fields}
            media = PostMedia(post_id=post_id, **filtered_media_info)
            db.add(media)
            media_objects.append(media)
        
        await db.flush()
        for media in media_objects:
            await db.refresh(media)
        
        return media_objects
    
    async def create_platform_post(self, db: AsyncSession, platform_post_data: Dict[str, Any]) -> PlatformPost:
        """Create a platform post record (pure data operation)"""
        platform_post = PlatformPost(**platform_post_data)
        db.add(platform_post)
        await db.flush()
        await db.refresh(platform_post)
        return platform_post
    
    async def create_platform_posts_batch(self, db: AsyncSession, platform_posts_data: List[Dict[str, Any]]) -> List[PlatformPost]:
        """Create multiple platform post records (pure data operation)"""
        platform_posts = []
        for platform_post_data in platform_posts_data:
            platform_post = PlatformPost(**platform_post_data)
            db.add(platform_post)
            platform_posts.append(platform_post)
        
        await db.flush()
        for platform_post in platform_posts:
            await db.refresh(platform_post)
        
        return platform_posts
    
    async def get_platform_post_by_id(self, db: AsyncSession, platform_post_id: int) -> Optional[PlatformPost]:
        """Get platform post by ID"""
        from sqlalchemy import select
        
        query = select(PlatformPost).where(PlatformPost.id == platform_post_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_platform_post(
        self, 
        db: AsyncSession,
        platform_post: PlatformPost, 
        update_data: Dict[str, Any]
    ) -> PlatformPost:
        """Update a platform post (pure data operation)"""
        for key, value in update_data.items():
            setattr(platform_post, key, value)
        
        await db.flush()
        await db.refresh(platform_post)
        return platform_post
    
    async def delete_platform_posts_by_post_id(self, db: AsyncSession, post_id: int) -> None:
        """Delete all platform posts for a given post ID"""
        from sqlalchemy import select, delete
        
        stmt = delete(PlatformPost).where(PlatformPost.post_id == post_id)
        await db.execute(stmt)
        await db.flush()
    
    async def delete_media_by_post_id(self, db: AsyncSession, post_id: int) -> None:
        """Delete all media for a given post ID"""
        from sqlalchemy import delete
        
        stmt = delete(PostMedia).where(PostMedia.post_id == post_id)
        await db.execute(stmt)
        await db.flush()
    
    async def get_scheduled_posts(self, db: AsyncSession, limit: Optional[int] = None) -> List[Post]:
        """Get posts scheduled for publication"""
        from sqlalchemy import select
        
        query = select(Post).options(
            selectinload(Post.media),
            selectinload(Post.platform_posts)
        ).where(
            and_(
                Post.status == PostStatus.SCHEDULED,
                Post.scheduled_at <= datetime.utcnow()
            )
        ).order_by(asc(Post.scheduled_at))
        
        if limit:
            query = query.limit(limit)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_posts_by_status(self, db: AsyncSession, status: PostStatus, user_id: Optional[int] = None) -> List[Post]:
        """Get posts by status"""
        from sqlalchemy import select
        
        query = select(Post).options(
            selectinload(Post.media),
            selectinload(Post.platform_posts)
        ).where(Post.status == status)
        
        if user_id:
            query = query.where(Post.user_id == user_id)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_post_stats(self, db: AsyncSession, user_id: int, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None, platform: Optional[str] = None) -> Dict[str, Any]:
        """Get user's post statistics with optional date filtering"""
        from sqlalchemy import select, func, cast, Date, join, exists, case, distinct
        from datetime import datetime, timedelta
        from app.features.posts.models.post import PlatformPost
        
        stats = {}
        conditions = [Post.user_id == user_id]
        
        # Add date filtering if provided
        if start_date:
            conditions.append(Post.created_at >= start_date)
        if end_date:
            conditions.append(Post.created_at <= end_date)
        
        # Add platform filtering if provided
        platform_condition = None
        if platform and platform.lower() != 'all':
            platform_condition = platform.lower()
        
        for status in PostStatus:
            if platform_condition:
                # If platform filter is applied, use a join with distinct to count posts
                # This ensures we only count posts that have platform posts for the specified platform
                query = select(func.count(func.distinct(Post.id))).select_from(
                    Post
                ).join(
                    PlatformPost, Post.id == PlatformPost.post_id
                ).where(
                    and_(
                        Post.user_id == user_id,
                        Post.status == status,
                        func.lower(PlatformPost.platform) == platform_condition,
                        *([Post.created_at >= start_date] if start_date else []),
                        *([Post.created_at <= end_date] if end_date else [])
                    )
                )
            else:
                query = select(func.count(Post.id)).where(
                    and_(*conditions, Post.status == status)
                )
            result = await db.execute(query)
            stats[status.value] = result.scalar() or 0
        
        # Total posts
        if platform_condition:
            total_query = select(func.count(func.distinct(Post.id))).select_from(
                Post
            ).join(
                PlatformPost, Post.id == PlatformPost.post_id
            ).where(
                and_(
                    Post.user_id == user_id,
                    func.lower(PlatformPost.platform) == platform_condition,
                    *([Post.created_at >= start_date] if start_date else []),
                    *([Post.created_at <= end_date] if end_date else [])
                )
            )
        else:
            total_query = select(func.count(Post.id)).where(and_(*conditions))
        total_result = await db.execute(total_query)
        stats['total'] = total_result.scalar() or 0
        
        # Daily statistics for charts (last 30 days if no date range specified)
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=30)
        if not end_date:
            end_date = datetime.utcnow()
        
        # Get daily breakdown
        # Build daily query with optional platform filter
        if platform_condition:
            # Use subquery to get distinct posts per platform first, then aggregate
            daily_query = select(
                cast(Post.created_at, Date).label('date'),
                func.count(func.distinct(Post.id)).label('total'),
                func.sum(case((Post.status == PostStatus.PUBLISHED, 1), else_=0)).label('published'),
                func.sum(case((Post.status == PostStatus.SCHEDULED, 1), else_=0)).label('scheduled'),
                func.sum(case((Post.status == PostStatus.DRAFT, 1), else_=0)).label('draft'),
                func.sum(case((Post.status == PostStatus.FAILED, 1), else_=0)).label('failed')
            ).select_from(
                Post
            ).join(
                PlatformPost, 
                and_(
                    Post.id == PlatformPost.post_id,
                    func.lower(PlatformPost.platform) == platform_condition
                )
            ).where(
                and_(
                    Post.user_id == user_id,
                    Post.created_at >= start_date,
                    Post.created_at <= end_date
                )
            ).group_by(cast(Post.created_at, Date)).order_by(cast(Post.created_at, Date))
        else:
            daily_query = select(
                cast(Post.created_at, Date).label('date'),
                func.count(Post.id).label('total'),
                func.sum(case((Post.status == PostStatus.PUBLISHED, 1), else_=0)).label('published'),
                func.sum(case((Post.status == PostStatus.SCHEDULED, 1), else_=0)).label('scheduled'),
                func.sum(case((Post.status == PostStatus.DRAFT, 1), else_=0)).label('draft'),
                func.sum(case((Post.status == PostStatus.FAILED, 1), else_=0)).label('failed')
            ).where(
                and_(
                    Post.user_id == user_id,
                    Post.created_at >= start_date,
                    Post.created_at <= end_date
                )
            ).group_by(cast(Post.created_at, Date)).order_by(cast(Post.created_at, Date))
        
        daily_result = await db.execute(daily_query)
        daily_stats = []
        for row in daily_result:
            daily_stats.append({
                'date': row.date.isoformat() if row.date else None,
                'total': row.total or 0,
                'published': int(row.published or 0),
                'scheduled': int(row.scheduled or 0),
                'draft': int(row.draft or 0),
                'failed': int(row.failed or 0)
            })
        
        stats['daily_stats'] = daily_stats
        
        # Platform-specific statistics (only if no platform filter is applied)
        from app.features.posts.models.post import PlatformPostStatus
        
        platform_query = select(
            PlatformPost.platform,
            func.count(PlatformPost.id).label('count'),
            func.sum(case((PlatformPost.status == PlatformPostStatus.PUBLISHED, 1), else_=0)).label('published_count')
        ).join(
            Post, PlatformPost.post_id == Post.id
        ).where(
            and_(
                Post.user_id == user_id,
                *([Post.created_at >= start_date] if start_date else []),
                *([Post.created_at <= end_date] if end_date else [])
            )
        ).group_by(PlatformPost.platform)
        
        platform_result = await db.execute(platform_query)
        platform_stats = {}
        for row in platform_result:
            platform_stats[row.platform] = {
                'total': row.count or 0,
                'published': int(row.published_count or 0)
            }
        
        stats['platform_stats'] = platform_stats
        
        return stats

    async def create_post_media_batch(self, db: AsyncSession, post_id: int, media_files) -> None:
        """Create multiple media files for a post"""
        from app.features.posts.models.post import PostMedia
        
        for idx, media_file in enumerate(media_files):
            media = PostMedia(
                post_id=post_id,
                media_type=MediaType.VIDEO if media_file.media_type == "video" else MediaType.IMAGE,
                file_url=media_file.file_url,
                file_name=media_file.file_name,
                file_size=media_file.file_size,
                mime_type=media_file.mime_type,
                order_index=idx
            )
            db.add(media)

    async def create_platform_posts_for_post(self, db: AsyncSession, post_id: int, platforms) -> None:
        """Create platform posts for a post"""
        from app.features.posts.models.post import PlatformPost
        
        for platform_target in platforms:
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
                        post_id=post_id,
                        platform_config=page_specific_config,
                        social_account_id=account_id,
                        platform=platform_target.platform.lower(),  # Normalize to lowercase
                        status=PlatformPostStatus.PENDING
                    )
                    db.add(platform_post)
            else:
                # Single platform post for non-Facebook platforms (Instagram, etc.)
                platform_post = PlatformPost(
                    post_id=post_id,
                    platform_config=platform_config_json,
                    social_account_id=account_id,
                    platform=platform_target.platform.lower(),  # Normalize to lowercase
                    status=PlatformPostStatus.PENDING
                )
                db.add(platform_post)
